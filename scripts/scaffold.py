"""Scaffold a venture repo from the venture-kit templates. Idempotent: never overwrites an existing file.

Usage:
  python scaffold.py --target <dir> --answers answers.json [--git]
  python scaffold.py --target <dir> --secrets-only

answers.json keys (uppercase, all optional; unknown {{PLACEHOLDERS}} are left for the onboard skill to fill):
  VENTURE_NAME, VENTURE_SLUG, GOAL, MISSION, CEO, REPO, MACHINE, MONTHLY_CAP, PER_TOOL, ONE_OFF, TRIAL,
  HARD_LIMITS, VENTURE_TENETS, TIMEZONE, DATE, RUNNER_PORT, N8N_PORT
Ports are picked so ventures on one PC never share them; the choice is remembered in ~/.venture-kit/ventures.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import secrets
import shutil
import socket
import subprocess
import sys
import unicodedata
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
KIT_VERSION = json.loads((KIT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
TEXT = {".md", ".json", ".yaml", ".yml", ".py", ".txt", ".csv", ".example", ".gitignore", ""}

# templates/docs file -> path in the venture repo
DOC_MAP = {
    "T01-project-instructions.md": "setup/claude-project-instructions.md",
    "T02-memory-index.md": "setup/memory-index.md",
    "T03-prfaq.md": "docs/prfaq.md",
    "T04-plan.md": "docs/plan.md",
    "T07-handbook.md": "docs/handbook.md",
    "what-works.md": "docs/what-works.md",
    "kit-feedback.md": "docs/kit-feedback.md",
    "T11-gate.md": "docs/templates/T11-gate.md",
    "T12-decision.md": "docs/templates/T12-decision.md",
    "T13-postmortem.md": "docs/templates/T13-postmortem.md",
    "T13-retro.md": "docs/templates/T13-retro.md",
    "T14-scorecard.md": "docs/templates/T14-scorecard.md",
    "T15-proposal.md": "docs/templates/T15-proposal.md",
}
SCRIPTS = ["worker_lib.py", "validate_contracts.py", "runner.py", "gen_n8n_workflow.py", "check_infra.py",
           "stage_input.py", "n8n_sync.py", "orchestrate.py", "stage_hash.py", "rekey.py"]


def render(text: str, ans: dict) -> str:
    return re.sub(r"\{\{([A-Z][A-Z0-9_]*)\}\}", lambda m: str(ans.get(m.group(1), m.group(0))), text)


def put(src: Path, dst: Path, ans: dict, created: list, skipped: list) -> None:
    if dst.exists():
        skipped.append(dst)
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix in TEXT or src.name.startswith("."):
        dst.write_text(render(src.read_text(encoding="utf-8"), ans), encoding="utf-8")
    else:
        shutil.copy2(src, dst)
    created.append(dst)


def port_free(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) != 0


def pick_ports(target: Path, registry: Path = Path.home() / ".venture-kit" / "ventures.json") -> dict:
    """A runner and n8n port pair no other venture on this PC has. 8765/5678 stay reserved for ventures made
    before v0.3.0, which have them built in."""
    known = json.loads(registry.read_text(encoding="utf-8")) if registry.exists() else {}
    known = {p: v for p, v in known.items() if Path(p).exists()}
    mine = known.get(str(target))
    if not mine:
        used = {v[k] for v in known.values() for k in ("RUNNER_PORT", "N8N_PORT")}
        mine = next({"RUNNER_PORT": 8765 + i, "N8N_PORT": 5678 + i} for i in range(1, 200)
                    if not {8765 + i, 5678 + i} & used and port_free(8765 + i) and port_free(5678 + i))
        known[str(target)] = mine
        registry.parent.mkdir(parents=True, exist_ok=True)
        registry.write_text(json.dumps(known, indent=2), encoding="utf-8")
    return mine


def write_secrets(target: Path) -> list[str]:
    """Generate RUNNER_TOKEN and N8N_ENCRYPTION_KEY once. Never prints the values."""
    done = []
    for rel, key, tmpl in (("secrets/.env", "RUNNER_TOKEN", "secrets/.env.example"),
                           ("orchestration/.env", "N8N_ENCRYPTION_KEY", "orchestration/.env.example")):
        p = target / rel
        if not p.exists():
            base = (target / tmpl).read_text(encoding="utf-8") if (target / tmpl).exists() else f"{key}=\n"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(base, encoding="utf-8")
        lines = p.read_text(encoding="utf-8").splitlines()
        val = secrets.token_urlsafe(32)
        changed = False
        for i, line in enumerate(lines):
            if line.startswith(key + "=") and (line.split("=", 1)[1].strip() in ("", "generated-by-setup",
                                                                                   "generated-by-setup-store-in-password-manager")):
                lines[i] = f"{key}={val}"
                changed = True
        if not any(line.startswith(key + "=") for line in lines):
            lines.append(f"{key}={val}")
            changed = True
        if changed:
            p.write_text("\n".join(lines) + "\n", encoding="utf-8")
            done.append(f"{rel}: generated {key}")
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--answers")
    ap.add_argument("--secrets-only", action="store_true")
    ap.add_argument("--git", action="store_true", help="git init and make the first commit")
    a = ap.parse_args()
    target = Path(a.target).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)

    if a.secrets_only:
        for line in write_secrets(target) or ["secrets already set"]:
            print(line)
        return 0

    ans = json.loads(Path(a.answers).read_text(encoding="utf-8")) if a.answers else {}
    ans.setdefault("DATE", dt.date.today().isoformat())
    ans.setdefault("KIT_VERSION", KIT_VERSION)
    if "VENTURE_NAME" in ans and "VENTURE_SLUG" not in ans:
        plain = unicodedata.normalize("NFKD", ans["VENTURE_NAME"]).encode("ascii", "ignore").decode()  # Café -> Cafe
        ans["VENTURE_SLUG"] = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")

    ans.setdefault("VENTURE_SLUG", re.sub(r"[^a-z0-9]+", "-", target.name.lower()).strip("-") or "venture")
    if (target / ".venture-kit-version").exists() and not (target / "config" / "runtime.yaml").exists():
        ports = {"RUNNER_PORT": 8765, "N8N_PORT": 5678}  # an older venture being topped up keeps what it runs on
    else:
        ports = pick_ports(target)
    for k, v in ports.items():
        ans.setdefault(k, v)

    created, skipped = [], []
    repo_t = KIT / "templates" / "repo"
    for src in sorted(repo_t.rglob("*")):
        if src.is_file():
            put(src, target / src.relative_to(repo_t), ans, created, skipped)
    for name, rel in DOC_MAP.items():
        put(KIT / "templates" / "docs" / name, target / rel, ans, created, skipped)
    for s in SCRIPTS:
        put(KIT / "scripts" / s, target / "scripts" / s, ans, created, skipped)
    (target / ".venture-kit-version").write_text(KIT_VERSION + "\n", encoding="utf-8")
    sec = write_secrets(target)

    if a.git and not (target / ".git").exists():
        subprocess.run(["git", "init", "-q"], cwd=target, check=True)
        subprocess.run(["git", "add", "-A"], cwd=target, check=True)
        subprocess.run(["git", "commit", "-q", "-m", f"Scaffold from venture-kit v{KIT_VERSION}"], cwd=target, check=False)

    live = [f for f in created if f.suffix in {".md", ".yaml", ".json"}
            and "templates" not in f.relative_to(target).parts and not f.name.startswith("_")]
    left = sorted({m for f in live
                   for m in re.findall(r"\{\{([A-Za-z_\- |]+)\}\}", f.read_text(encoding="utf-8"))})
    print(json.dumps({"target": str(target), "kit_version": KIT_VERSION, "created": len(created),
                      "skipped_existing": [str(p.relative_to(target)) for p in skipped], "secrets": sec,
                      "runner_port": ans["RUNNER_PORT"], "n8n_port": ans["N8N_PORT"],
                      "placeholders_left": left[:60]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
