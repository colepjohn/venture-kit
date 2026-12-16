"""PreToolUse hook for venture repos. A guard rail against mistakes, not a sandbox.

Blocks (exit 2, reason on stderr):
  1. Any file or shell tool (Bash and PowerShell) touching secrets/, orchestration/.env or a .env file.
     .env.example files are fine.
  2. Marking a stage output.json "passed" (Write, Edit or MultiEdit) when plan.md or decision-log.md is
     missing in that stage folder ("no log, no handoff"). The runner checks the same thing again.
Reads the hook event JSON from stdin. Exit 0 = allow.
"""
import json
import re
import sys
from pathlib import Path

SHELL = ("Bash", "PowerShell")
FILE_KEYS = {"Grep": ("path", "glob"), "Glob": ("path", "pattern")}  # others: file_path, path
EXAMPLE = re.compile(r"[^\s\"'`;|&<>()=]*\.env\.example\b", re.I)
DOTENV = re.compile(r"(?<![\w.-])\.env(?![\w-])", re.I)
SECRET_PATH = re.compile(r"(?<![\w.-])secrets[\\/]", re.I)
SECRET_WORD = re.compile(r"(?<![\w.-])secrets(?![\w.-])", re.I)  # bare folder name as an argument
PROSE = re.compile(r"\"[^\"]*\s[^\"]*\"|'[^']*\s[^']*'")  # quoted text with spaces, e.g. a commit message


def touches_secrets(tool: str, ti: dict) -> bool:
    if tool in SHELL:
        cmd = EXAMPLE.sub(" ", str(ti.get("command", "")))
        return bool(DOTENV.search(cmd) or SECRET_PATH.search(cmd) or SECRET_WORD.search(PROSE.sub(" ", cmd)))
    for key in FILE_KEYS.get(tool, ("file_path", "path")):
        val = EXAMPLE.sub("", str(ti.get(key) or ""))
        if DOTENV.search(val) or SECRET_WORD.search(val):
            return True
    return False


def resulting_text(tool: str, ti: dict, path: Path) -> str:
    """File content as it will be after this Write / Edit / MultiEdit."""
    if tool == "Write":
        return str(ti.get("content", ""))
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    for e in ti.get("edits") or [ti]:
        old, new = str(e.get("old_string", "")), str(e.get("new_string", ""))
        text = text.replace(old, new, -1 if e.get("replace_all") else 1) if old else new
    return text


def main() -> int:
    try:
        # bytes + explicit UTF-8: on Windows sys.stdin defaults to cp1252 and can crash, which would allow the call
        ev = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    except json.JSONDecodeError:
        return 0
    tool = ev.get("tool_name", "")
    ti = ev.get("tool_input", {}) or {}
    if touches_secrets(tool, ti):
        print("venture-kit guard: secrets are off-limits to agents. Ask the CEO to edit secrets/.env directly.",
              file=sys.stderr)
        return 2
    if tool in ("Write", "Edit", "MultiEdit") and \
            str(ti.get("file_path", "")).replace("\\", "/").endswith("/output.json"):
        p = Path(ti["file_path"])
        try:
            status = json.loads(resulting_text(tool, ti, p)).get("status")
        except (json.JSONDecodeError, AttributeError, OSError):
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
