"""Local runner: the only way n8n (or anything else) executes pipeline stages.

POST /run   {"job_id": "...", "stage": "..."}   Authorization: Bearer <RUNNER_TOKEN from secrets/.env>
GET  /health

Runs only stages listed in pipeline/stages.yaml:
  kind M -> python <worker> <job_id>
  kind J -> claude -p "/venture-kit:run-stage <stage> <job_id>" (subscription login; never --bare)
Then validates runs/<job>/<stage>/output.json against its contract and returns it.
Honors config/limits.yaml: kill_switch and max_claude_runs_per_hour.

Start: python scripts/runner.py   (binds 127.0.0.1:8765; override with RUNNER_HOST / RUNNER_PORT)
"""
from __future__ import annotations

import hmac
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402
from worker_lib import ROOT, ContractError, ledger, log, set_status, stage_def, stage_dir, validate  # noqa: E402

HOST = os.environ.get("RUNNER_HOST", "127.0.0.1")
PORT = int(os.environ.get("RUNNER_PORT", "8765"))
_claude_runs: list[float] = []
_lock = threading.Lock()
_busy: set[tuple[str, str]] = set()


def read_env(path: Path) -> dict:
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


def limits() -> dict:
    p = ROOT / "config" / "limits.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {}


def claude_cmd(stage: str, job_id: str) -> list[str]:
    exe = shutil.which("claude") or "claude"
    return [
        exe, "-p", f"/venture-kit:run-stage {stage} {job_id}",
        "--output-format", "json",
        "--permission-mode", "acceptEdits",
        "--allowedTools", "Read,Write,Edit,Glob,Grep,Bash(python scripts/*),Bash(python pipeline/workers/*)",
        "--permission-prompts", "none",
        "--max-turns", "40",
        "--strict-mcp-config",  # stage runs load no connectors unless a stage adds --mcp-config
    ] + (["--plugin-dir", os.environ["VENTURE_KIT_DIR"]] if os.environ.get("VENTURE_KIT_DIR") else [])


def run_stage(job_id: str, stage: str) -> tuple[int, dict]:
    lim = limits()
    if lim.get("kill_switch"):
        return 423, {"error": "kill_switch is on in config/limits.yaml"}
    try:
        sd = stage_def(stage)
    except ContractError as e:
        return 404, {"error": str(e)}
    key = (job_id, stage)
    with _lock:
        if key in _busy:
            return 409, {"error": "stage already running for this job"}
        _busy.add(key)
    try:
        start = time.time()
        cost = 0.0
        timeout = int(sd.get("timeout_s", 1800))
        set_status(job_id, stage, "running")
        if sd["kind"] == "M":
            cmd = [sys.executable, str(ROOT / sd["worker"]), job_id]
        else:
            with _lock:
                hour_ago = time.time() - 3600
                _claude_runs[:] = [t for t in _claude_runs if t > hour_ago]
                if len(_claude_runs) >= int(lim.get("max_claude_runs_per_hour", 20)):
                    set_status(job_id, stage, "failed", "hourly Claude run limit reached")
                    return 429, {"error": "max_claude_runs_per_hour reached"}
                _claude_runs.append(time.time())
            stage_dir(job_id, stage).mkdir(parents=True, exist_ok=True)
            cmd = claude_cmd(stage, job_id)
        log(stage, job_id, "start", cmd=" ".join(cmd[:3]))
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        if sd["kind"] == "J":
            try:
                res = json.loads(proc.stdout or "{}")
                cost = float(res.get("total_cost_usd") or 0)
                if res.get("is_error"):
                    proc_err = str(res.get("result", ""))[-2000:]
                    set_status(job_id, stage, "failed", proc_err)
                    ledger(job_id, stage, "J", cost, time.time() - start, "failed")
                    return 502, {"status": "failed", "error": proc_err}
            except json.JSONDecodeError:
                res = {}
        out = stage_dir(job_id, stage) / "output.json"
        if proc.returncode != 0 or not out.exists():
            set_status(job_id, stage, "failed", (proc.stderr or proc.stdout)[-2000:])
            ledger(job_id, stage, sd["kind"], cost, time.time() - start, "failed")
            return 500, {"status": "failed", "stderr": (proc.stderr or "")[-2000:]}
        doc = json.loads(out.read_text(encoding="utf-8"))
        validate(doc, stage)
        status = doc.get("status", "passed")
        set_status(job_id, stage, status)
        if sd["kind"] == "J":
            ledger(job_id, stage, "J", cost, time.time() - start, status)
        return 200, doc
    except subprocess.TimeoutExpired:
        set_status(job_id, stage, "failed", "timeout")
        return 504, {"status": "failed", "error": "timeout"}
    except ContractError as e:
        set_status(job_id, stage, "failed", str(e))
        return 422, {"status": "failed", "error": str(e)}
    finally:
        with _lock:
            _busy.discard(key)


class Handler(BaseHTTPRequestHandler):
    token = ""

    def _send(self, code: int, body: dict) -> None:
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _authed(self) -> bool:
        got = self.headers.get("Authorization", "")
        return bool(self.token) and hmac.compare_digest(got, f"Bearer {self.token}")

    def do_GET(self):  # noqa: N802
        if self.path == "/health":
            self._send(200, {"ok": True, "kill_switch": bool(limits().get("kill_switch")), "root": str(ROOT)})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        if self.path != "/run":
            return self._send(404, {"error": "not found"})
        if not self._authed():
            return self._send(401, {"error": "bad or missing bearer token"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            job_id, stage = str(body["job_id"]), str(body["stage"])
        except (KeyError, ValueError):
            return self._send(400, {"error": "body must be {job_id, stage}"})
        code, resp = run_stage(job_id, stage)
        self._send(code, resp)

    def log_message(self, fmt, *args):  # quieter default logging
        sys.stderr.write("runner: " + fmt % args + "\n")


def main() -> None:
    Handler.token = read_env(ROOT / "secrets" / ".env").get("RUNNER_TOKEN", "")
    if not Handler.token or Handler.token == "generated-by-setup":
        sys.exit("RUNNER_TOKEN missing in secrets/.env (run scripts/scaffold.py or /venture-kit:setup-infra)")
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"runner listening on http://{HOST}:{PORT} for {ROOT}", file=sys.stderr)
    srv.serve_forever()


if __name__ == "__main__":
    main()
