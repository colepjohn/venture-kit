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


def root_of(url):
    """The venture folder a runner serves, from its /health reply."""
    try:
        with urllib.request.urlopen(url, timeout=3) as r:
            return Path(json.load(r).get("root", "")).resolve()
    except Exception:  # noqa: BLE001
        return None


def ports():
    """Read config/runtime.yaml without needing pyyaml, so this check runs on a bare machine."""
    out = {"runner_port": 8765, "n8n_port": 5678}
    p = ROOT / "config" / "runtime.yaml"
    for line in p.read_text(encoding="utf-8").splitlines() if p.exists() else []:
        k, _, v = line.partition(":")
        if k in out and v.strip().isdigit():
            out[k] = int(v)
    return out


def main():
    rp, np = ports()["runner_port"], ports()["n8n_port"]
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
    serving = root_of(f"http://127.0.0.1:{rp}/health")
    if serving and serving != ROOT:
        add(f"runner port {rp} is ours", False, fix=f"It serves {serving}; change runner_port in config/runtime.yaml")
    add(f"runner up (127.0.0.1:{rp})", serving == ROOT, warn_only=True,
        fix="python scripts/runner.py (Task Scheduler: at logon)")
    add(f"n8n up (localhost:{np})", http_ok(f"http://127.0.0.1:{np}/healthz"), warn_only=True,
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
