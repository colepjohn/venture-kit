"""PreToolUse hook for venture repos.

Blocks (exit 2, reason on stderr):
  1. Any Read/Edit/Write/Bash touching secrets/, orchestration/.env or a .env file.
  2. Writing a stage output.json with status "passed" when plan.md or decision-log.md is missing
     in that stage folder ("no log, no handoff").
Reads the hook event JSON from stdin. Exit 0 = allow.
"""
import json
import re
import sys
from pathlib import Path

SECRET = re.compile(r"(^|[\\/\s\"'])(secrets[\\/]|orchestration[\\/]\.env|\.env(\s|$|[\"']))")


def main() -> int:
    try:
        ev = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    tool = ev.get("tool_name", "")
    ti = ev.get("tool_input", {}) or {}
    target = " ".join(str(ti.get(k, "")) for k in ("file_path", "path", "command", "pattern"))
    if tool in ("Read", "Edit", "Write", "MultiEdit", "Bash", "Grep", "Glob") and SECRET.search(" " + target):
        if not target.strip().endswith(".env.example"):
            print("venture-kit guard: secrets are off-limits to agents. Ask the CEO to edit secrets/.env directly.",
                  file=sys.stderr)
            return 2
    if tool == "Write" and str(ti.get("file_path", "")).replace("\\", "/").endswith("/output.json"):
        p = Path(ti["file_path"])
        try:
            status = json.loads(ti.get("content", "{}")).get("status")
        except json.JSONDecodeError:
            status = None
        if status == "passed":
            missing = [n for n in ("plan.md", "decision-log.md") if not (p.parent / n).exists()]
            if missing:
                print(f"venture-kit guard: no log, no handoff. Write {', '.join(missing)} in {p.parent} first.",
                      file=sys.stderr)
                return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
