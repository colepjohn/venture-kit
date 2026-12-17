"""Local runner: the only way n8n (or anything else) executes pipeline stages.

POST /run   {"job_id": "...", "stage": "..."}   Authorization: Bearer <RUNNER_TOKEN from secrets/.env>
GET  /health

Runs only stages listed in pipeline/stages.yaml:
  kind M -> python <worker> <job_id>
  kind J -> claude -p "/venture-kit:run-stage <stage> <job_id>" (subscription login; never --bare)
Then validates runs/<job>/<stage>/output.json against its contract, checks that a "passed" output has its plan,
decision log and gate score, and returns it. A stage already passed for the same input is returned without rerunning.
Model for a J stage: `model:` in stages.yaml, else the owner role card's `model:`, else the CLI default.
Honors config/limits.yaml: kill_switch and max_claude_runs_per_hour.

Start: python scripts/runner.py   (binds 127.0.0.1 and the runner_port in config/runtime.yaml;
override with RUNNER_HOST / RUNNER_PORT)
"""
from __future__ import annotations

import hmac
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402
from worker_lib import (  # noqa: E402
    JOB_ID, ROOT, ContractError, feedback_pending, hash_files, input_hash, ledger, log, runtime, set_status, stage_def,
    stage_dir, upstream, validate)

HOST = os.environ.get("RUNNER_HOST", "127.0.0.1")
PORT = int(os.environ.get("RUNNER_PORT") or runtime()["runner_port"])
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


def stage_model(sd: dict) -> str:
    if sd.get("model"):
        return str(sd["model"])
    card = ROOT / ".claude" / "agents" / f"{sd.get('owner')}.md"
    m = re.search(r"^model:\s*([\w.\[\]-]+)\s*$", card.read_text(encoding="utf-8"), re.M) if card.exists() else None
    return m.group(1) if m else ""


def child_env() -> dict:
    """UTF-8 everywhere, and `python` inside a stage means the Python that runs this runner (the repo .venv)."""
    env = {**os.environ, "PYTHONUTF8": "1"}
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
    return env


def run_proc(cmd: list[str], timeout: int) -> subprocess.CompletedProcess:
    """subprocess.run, but a timeout kills the whole process tree. On Windows `claude` is a .cmd wrapper, so
    killing only the direct child leaves Claude running and blocks on its open pipes."""
    win = os.name == "nt"
    proc = subprocess.Popen(cmd, cwd=ROOT, env=child_env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, encoding="utf-8", errors="replace", start_new_session=not win)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if win:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        raise
    return subprocess.CompletedProcess(cmd, proc.returncode, out, err)


def already_passed(job_id: str, stage: str) -> dict | None:
    """The stage's output if it passed for the current upstream input, so a retry costs nothing."""
    out = stage_dir(job_id, stage) / "output.json"
    try:
        doc = json.loads(out.read_text(encoding="utf-8"))
        key = input_hash(upstream(job_id, stage)[0], hash_files(stage_def(stage), job_id))
        if doc.get("status") == "passed" and doc.get("input_hash") == key and not feedback_pending(job_id, stage):
            validate(doc, stage)
            return doc
    except (OSError, json.JSONDecodeError, ContractError):
        pass
    return None


def worker_verdict(job_id: str, stage: str, paid: bool) -> dict | None:
    """The worker's own failed/blocked result, sent as HTTP 200 so n8n stops instead of retrying. Workers already
    retry transient errors themselves, and an HTTP retry would buy a `paid: true` stage again. The text goes under
    "reason", never "error": n8n retries a 200 whose JSON has an "error" key (seen on n8n 3.6.4)."""
    st = json.loads((stage_dir(job_id, stage) / "status.json").read_text(encoding="utf-8"))
    if st.get("status") in ("failed", "blocked"):
        return {"status": st["status"], "reason": st.get("note") or "see the worker log"}
    if paid:
        set_status(job_id, stage, "failed", "paid worker crashed")
        return {"status": "failed", "reason": "paid worker crashed: check for a charge before rerunning"}
    return None


def check_handoff(doc: dict, sd: dict, d: Path) -> None:
    """No log, no handoff; no gate score, no pass. Enforced here whatever tool wrote the file."""
    if doc.get("status") != "passed":
        return
    missing = [n for n in ("plan.md", "decision-log.md") if not (d / n).exists()]
    if missing:
        raise ContractError(f"passed without {', '.join(missing)}")
    if sd.get("gate") and not (doc.get("gate") or {}).get("score", 0) >= 8:
        raise ContractError(f"passed without a {sd['gate']} score of 8 or more")


def claude_cmd(stage: str, job_id: str, model: str = "", extra_tools: list[str] | None = None) -> list[str]:
    """extra_tools: per-stage `tools:` from stages.yaml, e.g. Task (gate subagents), WebFetch, WebSearch."""
    exe = shutil.which("claude") or "claude"
    tools = "Read,Write,Edit,Glob,Grep,Bash(python scripts/*),Bash(python pipeline/workers/*)"
    if extra_tools:
        tools += "," + ",".join(extra_tools)
    return [
        exe, "-p", f"/venture-kit:run-stage {stage} {job_id}",
        "--output-format", "json",
        "--permission-mode", "acceptEdits",
        "--allowedTools", tools,
        "--permission-prompts", "none",
        "--max-turns", "40",
        "--strict-mcp-config",  # stage runs load no connectors unless a stage adds --mcp-config
    ] + (["--model", model] if model else []) + (["--plugin-dir", os.environ["VENTURE_KIT_DIR"]] if os.environ.get("VENTURE_KIT_DIR") else [])


def run_stage(job_id: str, stage: str) -> tuple[int, dict]:
    lim = limits()
    if lim.get("kill_switch"):
        return 423, {"error": "kill_switch is on in config/limits.yaml"}
    try:
        sd = stage_def(stage)
    except ContractError as e:
        return 404, {"error": str(e)}
    if not JOB_ID.fullmatch(job_id):
        return 400, {"error": "job_id must be 3-81 characters a-z, 0-9 and -"}
    key = (job_id, stage)
    with _lock:
        if key in _busy:
            return 409, {"error": "stage already running for this job"}
        _busy.add(key)
    try:
        done = already_passed(job_id, stage) if sd["kind"] == "J" else None
        if done:
            log(stage, job_id, "skip: already passed for this input")
            return 200, done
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
            cmd = claude_cmd(stage, job_id, stage_model(sd), sd.get("tools"))
        log(stage, job_id, "start", cmd=" ".join(cmd[:3]))
        proc = run_proc(cmd, timeout)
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
        if sd["kind"] == "M" and proc.returncode != 0:
            verdict = worker_verdict(job_id, stage, bool(sd.get("paid")))
            if verdict:
                return 200, verdict
        if proc.returncode != 0 or not out.exists():
            set_status(job_id, stage, "failed", (proc.stderr or proc.stdout)[-2000:])
            if sd["kind"] == "J":  # mechanical workers write their own ledger row
                ledger(job_id, stage, "J", cost, time.time() - start, "failed")
            return 500, {"status": "failed", "stderr": (proc.stderr or "")[-2000:]}
        doc = json.loads(out.read_text(encoding="utf-8"))
        validate(doc, stage)
        check_handoff(doc, sd, out.parent)
        status = doc.get("status", "passed")
        set_status(job_id, stage, status)
        if sd["kind"] == "J":
            ledger(job_id, stage, "J", cost, time.time() - start, status)
        return 200, doc
    except subprocess.TimeoutExpired:
        set_status(job_id, stage, "failed", "timeout")
        if sd.get("paid"):
            return 200, {"status": "failed", "reason": "timeout on a paid stage: check for a charge before rerunning"}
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
