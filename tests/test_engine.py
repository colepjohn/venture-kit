"""Pipeline engine tests on a throwaway venture: orchestrator, revise loops, runner results, Windows paths.

Run: python -m pytest tests  (or: python tests/test_engine.py). No Claude, n8n or network needed.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
JOB = "job-001"

STAGES = """venture: t
stages:
  - {name: draft, kind: J, owner: writer, contract: contracts/any.schema.json}
  - {name: lint, kind: M, owner: ops, worker: pipeline/workers/lint.py, contract: contracts/any.schema.json, revise: draft, inputs: [draft]}
  - {name: buy, kind: M, owner: ops, worker: pipeline/workers/buy.py, contract: contracts/any.schema.json, paid: true, inputs: [lint]}
"""
HEAD = """import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from worker_lib import Result, file_entry, run_worker
"""
LINT = HEAD + """
def do_work(up, ctx):
    if up["draft"]["text"] == "crash":
        raise ValueError("bug")
    bad = up["draft"]["text"] == "bad"
    return Result({"ok": not bad}, "failed" if bad else "passed", [{"problem": "bad text \u201d"}] if bad else [])
sys.exit(run_worker("lint", sys.argv[1], do_work))
"""
BUY = HEAD + """
def do_work(up, ctx):
    with open(ctx["dir"] / "charges.txt", "a") as f:
        f.write("x")
    (ctx["dir"] / "a.bin").write_bytes(b"1")
    if (Path(__file__).parent / "fail-buy").exists():
        raise ConnectionError("lost after paying")
    return Result({"assets": [file_entry(ctx["dir"] / "a.bin")]}, cost_usd=1.5)
sys.exit(run_worker("buy", sys.argv[1], do_work))
"""


class Venture:
    def __init__(self):
        self.root = Path(tempfile.mkdtemp()) / "v"
        ans = self.root.parent / "answers.json"
        ans.write_text(json.dumps({"VENTURE_NAME": "t", "MONTHLY_CAP": 1, "PER_TOOL": 1, "ONE_OFF": 1}))
        subprocess.run([sys.executable, str(KIT / "scripts" / "scaffold.py"), "--target", str(self.root),
                        "--answers", str(ans)], check=True, capture_output=True,
                       env={**os.environ, "USERPROFILE": str(self.root.parent), "HOME": str(self.root.parent)})
        self.put("pipeline/stages.yaml", STAGES)
        self.put("contracts/any.schema.json", '{"type": "object"}')
        self.put("pipeline/workers/lint.py", LINT)
        self.put("pipeline/workers/buy.py", BUY)

    def put(self, rel, text):
        (self.root / rel).write_text(text, encoding="utf-8")

    def py(self, *args, timeout=60):
        return subprocess.run([sys.executable, *args], cwd=self.root, capture_output=True, encoding="utf-8",
                              errors="replace", timeout=timeout, env={**os.environ, "VENTURE_ROOT": str(self.root)})

    def orch(self, *args):
        return self.py("scripts/orchestrate.py", JOB, *args)

    def info(self, stage):
        return json.loads(self.py("scripts/stage_input.py", stage, JOB).stdout)

    def draft(self, text):
        """Stand in for the judgment stage."""
        i = self.info("draft")
        d = self.root / "runs" / JOB / "draft"
        d.mkdir(parents=True, exist_ok=True)
        (d / "output.json").write_text(json.dumps({
            "job_id": JOB, "stage": "draft", "version": 1, "status": "passed", "inputs": i["inputs"],
            "input_hash": i["input_hash"], "payload": {"text": text}, "decision_log": "x",
            "created_at": i["created_at"]}), encoding="utf-8")

    def run_stage(self, stage):
        code = f"import sys,json; sys.path.insert(0,'scripts'); import runner; print(json.dumps(runner.run_stage('{JOB}','{stage}')))"
        r = self.py("-c", code)
        return json.loads(r.stdout.strip().splitlines()[-1])


def test_happy_path():
    v = Venture()
    r = v.orch()
    assert r.returncode == 3 and "run-stage draft" in r.stdout, r
    v.draft("good")
    r = v.orch()
    assert r.returncode == 0, r
    assert v.orch("--status").returncode == 0 and v.orch("--archive").returncode == 0
    doc = json.loads((v.root / "runs" / JOB / "buy" / "output.json").read_text(encoding="utf-8"))
    assert doc["cost_usd"] == 1.5 and doc["payload"]["assets"][0]["path"] == f"runs/{JOB}/buy/a.bin", doc
    key = v.py("scripts/stage_hash.py", JOB, "lint").stdout.strip()
    assert key == v.info("lint")["input_hash"]


def test_revise_loop_really_reruns_the_stage():
    v = Venture()
    v.draft("bad")
    r = v.orch()
    assert r.returncode == 3 and "run-stage draft" in r.stdout, r
    assert v.info("draft")["already_passed"] is False, "feedback is waiting, so the draft is not done"
    again = v.orch()  # asking again before anyone revised must not use up a loop
    assert again.returncode == 3 and "run-stage draft" in again.stdout, again
    assert "loop 1 of 2" in again.stdout, again
    v.draft("good")
    assert v.info("draft")["already_passed"] is True
    assert v.orch().returncode == 0


def test_revise_loop_escalates():
    v = Venture()
    codes = []
    for _ in range(3):
        v.draft("bad")
        codes.append(v.orch().returncode)
    assert codes == [3, 3, 4], codes


def test_worker_crash_after_failed_output_stops():
    v = Venture()
    v.draft("bad")
    v.orch()
    v.draft("crash")
    assert v.orch().returncode == 1


def test_runner_reports_worker_verdict_so_n8n_does_not_retry():
    v = Venture()
    v.draft("bad")
    code, doc = v.run_stage("lint")
    assert code == 200 and doc["status"] == "failed", (code, doc)
    assert "error" not in doc, "n8n retries any response that has an error key"
    code, doc = v.run_stage("buy")  # its input has not passed
    assert code == 200 and doc["status"] == "blocked", (code, doc)


def test_paid_stage_is_charged_once():
    v = Venture()
    v.draft("good")
    assert v.run_stage("lint")[1]["status"] == "passed"
    v.put("pipeline/workers/fail-buy", "")
    code, doc = v.run_stage("buy")
    assert code == 200 and doc["status"] == "failed", (code, doc)  # an HTTP error would make n8n pay again
    assert "error" not in doc
    assert (v.root / "runs" / JOB / "buy" / "charges.txt").read_text() == "x"


def test_input_key():
    v = Venture()
    code = ("import sys,json; sys.path.insert(0,'scripts'); from worker_lib import input_hash as h; "
            "t=lambda x: h({'a': x}); print(json.dumps([t({'fetched_at':'2026-01-01T10:00:00Z'})==t({'fetched_at':'2027-01-01T10:00:00Z'}),"
            "t({'cut_at':1.5})==t({'cut_at':9.5}), h({},['a.txt'])==h({},['a.txt'])]))")
    assert json.loads(v.py("-c", code).stdout) == [True, False, True]
    v.draft("good")
    v.orch()
    w = v.root / "pipeline/workers/lint.py"
    src = w.read_bytes().replace(b"\r\n", b"\n")
    key = v.info("lint")["input_hash"]
    w.write_bytes(src.replace(b"\n", b"\r\n"))
    assert v.info("lint")["input_hash"] == key, "line endings must not change the key"
    w.write_bytes(src + b"# fixed\n")
    assert v.info("lint")["already_passed"] is False, "a changed worker must run again"


def test_ventures_get_their_own_ports():
    """Uses a temporary registry, so the real one in the home folder is not touched."""
    sys.path.insert(0, str(KIT / "scripts"))
    import scaffold
    d = Path(tempfile.mkdtemp())
    for n in ("a", "b"):
        (d / n).mkdir()
    reg = d / "reg" / "ventures.json"
    a, b = scaffold.pick_ports(d / "a", reg), scaffold.pick_ports(d / "b", reg)
    assert a != b and not set(a.values()) & set(b.values()) and 8765 not in a.values(), (a, b)
    assert scaffold.pick_ports(d / "a", reg) == a, "a venture keeps its ports"


def test_ports_reach_every_file():
    v = Venture()
    run = dict(re.findall(r"^(\w+_port): (\d+)$", (v.root / "config/runtime.yaml").read_text(encoding="utf-8"), re.M))
    assert f"127.0.0.1:{run['n8n_port']}:5678" in (v.root / "orchestration/docker-compose.yml").read_text(encoding="utf-8")
    assert v.py("scripts/gen_n8n_workflow.py").returncode == 0
    assert f"host.docker.internal:{run['runner_port']}/run" in (v.root / "orchestration/workflows/pipeline.json").read_text()
    (v.root / "config/runtime.yaml").unlink()  # a venture from before v0.3.0
    v.py("scripts/gen_n8n_workflow.py")
    assert "host.docker.internal:8765/run" in (v.root / "orchestration/workflows/pipeline.json").read_text()


def test_rekey():
    v = Venture()
    v.draft("good")
    out = v.root / "runs" / JOB / "draft" / "output.json"
    doc = json.loads(out.read_text())
    good = doc["input_hash"]
    out.write_text(json.dumps({**doc, "input_hash": "old-key-12345"}))
    r = v.py("scripts/rekey.py", JOB, "--reason", "test")
    assert r.returncode == 0 and json.loads(out.read_text(encoding="utf-8"))["input_hash"] == good, r
    assert f"old-key-1234 -> {good[:12]}" in (v.root / "ledger" / "rekey.log").read_text()


def test_doc2md_utf8():
    d = Path(tempfile.mkdtemp())
    xml = "<doc><paragraph heading='1'>Caf\u00e9 \u201d \U0001f7e2</paragraph></doc>"
    (d / "in.json").write_text(json.dumps({"data": {"xml": xml}}, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, str(KIT / "scripts" / "doc2md.py"), str(d / "in.json"), str(d / "o.md")],
                       capture_output=True)
    assert r.returncode == 0, r.stderr[-300:]
    assert (d / "o.md").read_text(encoding="utf-8").startswith("# Caf\u00e9 \u201d \U0001f7e2")


if __name__ == "__main__":
    bad = 0
    for name, fn in [(n, f) for n, f in list(globals().items()) if n.startswith("test_")]:
        try:
            fn()
            print("ok  ", name)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print("FAIL", name, ascii(repr(e))[:400])
    sys.exit(bool(bad))
