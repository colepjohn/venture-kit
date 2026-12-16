"""Validate stage outputs against their contracts.

Usage:
  python scripts/validate_contracts.py runs/<job>/<stage>/output.json [...]
  python scripts/validate_contracts.py --job <job_id>      # every stage output of one job
  python scripts/validate_contracts.py --schemas           # check every schema file parses and is valid
Exit 0 when everything is valid, 1 otherwise.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jsonschema import Draft202012Validator  # noqa: E402
from worker_lib import ROOT, ContractError, validate  # noqa: E402


def check_file(p: Path) -> bool:
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
        validate(doc, doc.get("stage", ""))
        print(f"OK    {p}")
        return True
    except (ContractError, json.JSONDecodeError) as e:
        print(f"FAIL  {p}: {e}")
        return False


def main(argv: list[str]) -> int:
    ok = True
    if not argv:
        print(__doc__)
        return 1
    if argv[0] == "--schemas":
        for s in sorted((ROOT / "contracts").glob("*.json")):
            try:
                Draft202012Validator.check_schema(json.loads(s.read_text(encoding="utf-8")))
                print(f"OK    {s.name}")
            except Exception as e:  # noqa: BLE001
                ok = False
                print(f"FAIL  {s.name}: {e}")
    elif argv[0] == "--job":
        files = sorted((ROOT / "runs" / argv[1]).glob("*/output.json"))
        if not files:
            print("no outputs found")
            return 1
        ok = all([check_file(f) for f in files])
    else:
        ok = all([check_file(Path(a)) for a in argv])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
