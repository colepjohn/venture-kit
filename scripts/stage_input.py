"""Everything a judgment stage needs to fill its envelope, so the model computes nothing by hand.

Prints JSON: inputs (upstream output paths), input_hash, created_at, already_passed.
Usage: python scripts/stage_input.py <stage> <job_id>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worker_lib import ContractError, feedback_pending, hash_files, input_hash, now, stage_def, stage_dir, upstream  # noqa: E402


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    stage, job_id = sys.argv[1:]
    try:
        stage_def(stage)
        payloads, paths = upstream(job_id, stage)
        out = stage_dir(job_id, stage) / "output.json"
    except ContractError as e:
        print(json.dumps({"error": str(e)}))
        return 1
    key = input_hash(payloads, hash_files(stage_def(stage), job_id))  # same key the orchestrator checks
    prev = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    print(json.dumps({"inputs": paths, "input_hash": key, "created_at": now(),
                      "already_passed": prev.get("status") == "passed" and prev.get("input_hash") == key
                      and not feedback_pending(job_id, stage)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
