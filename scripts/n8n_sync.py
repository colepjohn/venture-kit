"""Move workflows between the repo and the running n8n container, without a shared folder.

  python scripts/n8n_sync.py import   orchestration/workflows/*.json -> n8n, plus the "venture-runner" credential
                                      built from RUNNER_TOKEN in secrets/.env (the token is never printed)
  python scripts/n8n_sync.py export   every workflow in n8n -> orchestration/backup/  (run nightly, then commit)

Why not a bind mount: on Windows, Docker Desktop asks for approval in a popup and `docker compose up` hangs until
someone clicks it. Why not an n8n schedule: the Execute Command node is disabled, so n8n cannot run its own CLI.
Importing unpublishes a workflow that was live: publish it again in the n8n editor afterwards.
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_n8n_workflow import stable_id, venture_slug  # noqa: E402
from worker_lib import ROOT  # noqa: E402

ORCH = ROOT / "orchestration"
COMPOSE = ["docker", "compose"]


def dc(*args: str, stdin: str | None = None, timeout: int = 120) -> str:
    r = subprocess.run([*COMPOSE, *args], cwd=ORCH, input=stdin, capture_output=True, encoding="utf-8",
                       errors="replace", timeout=timeout)
    if r.returncode != 0:
        sys.exit(f"docker compose {args[0]} failed: {(r.stderr or r.stdout)[-800:]}")
    return r.stdout


def sh(script: str, stdin: str | None = None) -> str:
    return dc("exec", "-T", "n8n", "sh", "-c", script, stdin=stdin)


def runner_token() -> str:
    for line in (ROOT / "secrets" / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("RUNNER_TOKEN="):
            return line.split("=", 1)[1].strip()
    sys.exit("RUNNER_TOKEN missing in secrets/.env (run scaffold.py --secrets-only)")


def do_import() -> None:
    files = sorted((ORCH / "workflows").glob("*.json"))
    if not files:
        sys.exit("no workflows found: run scripts/gen_n8n_workflow.py first")
    cred = [{"id": stable_id(venture_slug(), "credential"), "name": "venture-runner", "type": "httpHeaderAuth",
             "data": {"name": "Authorization", "value": f"Bearer {runner_token()}"}}]
    # over stdin and removed at once, so the token is in no host file, argument list or log
    sh("umask 077; f=$(mktemp); cat > $f; n8n import:credentials --input=$f >/dev/null; rc=$?; rm -f $f; exit $rc",
       stdin=json.dumps(cred))
    print("imported credential venture-runner")
    for f in files:
        sh("f=$(mktemp); cat > $f; n8n import:workflow --input=$f >/dev/null; rc=$?; rm -f $f; exit $rc",
           stdin="[" + f.read_text(encoding="utf-8") + "]")
        print(f"imported {f.name}")
    print("imported workflows are NOT live: publish them in n8n (an import also switches off ones that were live)")


def do_export() -> None:
    raw = sh("f=$(mktemp); n8n export:workflow --all --output=$f >/dev/null; rc=$?; cat $f; rm -f $f; exit $rc")
    out = ORCH / "backup"
    out.mkdir(exist_ok=True)
    flows = json.loads(raw)
    for wf in flows:
        (out / f"{wf['id']}.json").write_text(json.dumps(wf, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"exported {len(flows)} workflows to {out}")


if __name__ == "__main__":
    if sys.argv[1:] == ["import"]:
        do_import()
    elif sys.argv[1:] == ["export"]:
        do_export()
    else:
        sys.exit(__doc__)
