"""Infrastructure check for a venture repo. Prints a 🟢🟡🔴 scorecard; exit 1 if any 🔴.

Usage: python scripts/check_infra.py [--json]
"""
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def ver(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", timeout=20).stdout.strip().splitlines()[0]
    except Exception:  # noqa: BLE001
        return ""


def http_ok(url):
    try:
        with urllib.request.urlopen(url, timeout=3) as r:
            return r.status < 500
    except Exception:  # noqa: BLE001
        return False


def env_has(path, key):
    p = ROOT / path
    if not p.exists():
        return False
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith(key + "="):
            v = line.split("=", 1)[1].strip()
            return bool(v) and not v.startswith("generated-by-setup")
    return False


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252 and crash on 🟢
    checks = []

    def add(name, ok, warn_only=False, fix=""):
        checks.append({"check": name, "signal": "🟢" if ok else ("🟡" if warn_only else "🔴"), "fix": "" if ok else fix})

    add("git installed", bool(shutil.which("git")), fix="Install Git for Windows")
    add("python 3.12+", sys.version_info >= (3, 12), fix="Install Python 3.12+")
    add("python on PATH (safety hook)", ver(["python", "--version"]).startswith("Python 3"),
        fix="The secrets hook runs `python`; add Python to PATH and turn off the Microsoft Store alias")
    add("claude CLI", bool(shutil.which("claude")), fix="Install Claude Code and sign in with the Max account")
    add("node", bool(shutil.which("node")), warn_only=True, fix="Install Node 20+ (needed for some tools)")
    add("docker", bool(shutil.which("docker")), warn_only=True, fix="CEO: install Docker Desktop (WSL2), enable start at login")
    docker_up = bool(shutil.which("docker")) and ver(["docker", "info", "--format", "{{.ServerVersion}}"]) != ""
    add("docker running", docker_up, warn_only=True, fix="Start Docker Desktop")
    add("repo is git", (ROOT / ".git").exists(), fix="git init && git add -A && git commit")
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8") if (ROOT / ".gitignore").exists() else ""
    add("secrets ignored by git", "secrets/" in gi, fix="Add secrets/* to .gitignore")
    add("RUNNER_TOKEN set", env_has("secrets/.env", "RUNNER_TOKEN"), fix="Run scripts/scaffold.py --secrets-only")
    add("n8n key set", env_has("orchestration/.env", "N8N_ENCRYPTION_KEY"), warn_only=True,
        fix="Run scripts/scaffold.py --secrets-only; store the key in a password manager")
    add("runner up (127.0.0.1:8765)", http_ok("http://127.0.0.1:8765/health"), warn_only=True,
        fix="python scripts/runner.py (Task Scheduler: at logon)")
    add("n8n up (localhost:5678)", http_ok("http://127.0.0.1:5678/healthz"), warn_only=True,
        fix="cd orchestration && docker compose up -d")
    try:
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_contracts.py"), "--schemas"],
                           capture_output=True, encoding="utf-8", errors="replace", timeout=60)
        add("contracts valid", r.returncode == 0, fix=r.stdout[-500:])
    except Exception as e:  # noqa: BLE001
        add("contracts valid", False, fix=str(e))

    if "--json" in sys.argv:
        print(json.dumps(checks, indent=2, ensure_ascii=False))
    else:
        reds = sum(c["signal"] == "🔴" for c in checks)
        yel = sum(c["signal"] == "🟡" for c in checks)
        print(f"Infra check: {len(checks) - reds - yel} 🟢 · {yel} 🟡 · {reds} 🔴")
        for c in checks:
            print(f"{c['signal']} {c['check']}" + (f"  → {c['fix']}" if c["fix"] else ""))
    return 1 if any(c["signal"] == "🔴" for c in checks) else 0


if __name__ == "__main__":
    sys.exit(main())
