"""Cases for scripts/guard.py. Run: python -m pytest tests  (or: python tests/test_guard.py)"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

GUARD = Path(__file__).resolve().parents[1] / "scripts" / "guard.py"
BLOCK, ALLOW = 2, 0


def run(tool, ti):
    ev = json.dumps({"tool_name": tool, "tool_input": ti}, ensure_ascii=False).encode("utf-8")
    return subprocess.run([sys.executable, str(GUARD)], input=ev, capture_output=True).returncode


SECRETS = [
    (BLOCK, "Read", {"file_path": r"C:\v\secrets\.env"}),
    (BLOCK, "Read", {"file_path": "C:/v/orchestration/.env"}),
    (BLOCK, "Glob", {"pattern": "secrets/**"}),
    (BLOCK, "Grep", {"pattern": "TOKEN", "path": "secrets"}),
    (BLOCK, "Grep", {"pattern": "TOKEN", "glob": "secrets/**"}),
    (BLOCK, "Bash", {"command": "cat secrets/.env"}),
    (BLOCK, "Bash", {"command": "cd secrets; cat *"}),
    (BLOCK, "Bash", {"command": "cat .env;ls"}),
    (BLOCK, "Bash", {"command": "cat .env|head"}),
    (BLOCK, "Bash", {"command": "cat $(echo .env)"}),
    (BLOCK, "Bash", {"command": "cat SECRETS/.ENV"}),
    (BLOCK, "Bash", {"command": "cat secrets/.env secrets/.env.example"}),
    (BLOCK, "Bash", {"command": "cat secrets/.env # caf\u00e9 \u201d \U0001f534"}),
    (BLOCK, "PowerShell", {"command": r"Get-Content secrets\.env"}),
    (BLOCK, "PowerShell", {"command": r"gc .\orchestration\.env"}),
    (ALLOW, "Read", {"file_path": r"C:\v\secrets\.env.example"}),
    (ALLOW, "Read", {"file_path": r"C:\v\docs\plan.md"}),
    (ALLOW, "Bash", {"command": "cat secrets/.env.example"}),
    (ALLOW, "Bash", {"command": "python scripts/scaffold.py --target . --secrets-only"}),
    (ALLOW, "Bash", {"command": "git commit -m 'explain secrets handling'"}),
    (ALLOW, "Bash", {"command": "python -m venv .venv"}),
    (ALLOW, "Bash", {"command": "grep process.env app.js"}),
    (ALLOW, "PowerShell", {"command": "$env:PATH"}),
]


def test_secrets():
    wrong = [(t, ti) for want, t, ti in SECRETS if run(t, ti) != want]
    assert not wrong, wrong


def test_no_log_no_handoff():
    d = Path(tempfile.mkdtemp())
    out = d / "output.json"
    out.write_text('{"status": "needs_review"}', encoding="utf-8")
    edit = {"old_string": '"needs_review"', "new_string": '"passed"'}
    passing = [("Write", {"file_path": str(out), "content": '{"status": "passed"}'}),
               ("Edit", {"file_path": str(out), **edit}),
               ("MultiEdit", {"file_path": str(out), "edits": [edit]})]
    assert [run(*c) for c in passing] == [BLOCK] * 3
    assert run("Write", {"file_path": str(out), "content": '{"status": "needs_review"}'}) == ALLOW
    for n in ("plan.md", "decision-log.md"):
        (d / n).write_text("x", encoding="utf-8")
    assert [run(*c) for c in passing] == [ALLOW] * 3


if __name__ == "__main__":
    test_secrets()
    test_no_log_no_handoff()
    print("guard: all cases pass")
