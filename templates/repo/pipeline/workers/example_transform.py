"""example-transform worker. Mechanical, idempotent, no LLM. Template T10."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from worker_lib import run_worker  # noqa: E402


def do_work(upstream: dict) -> dict:
    """Pure function: upstream payloads in, this stage's payload out."""
    research = upstream.get("example-research", {})
    items = research.get("items", [])
    return {"summary": f"{len(items)} items transformed", "items": items}


if __name__ == "__main__":
    sys.exit(run_worker("example-transform", sys.argv[1], do_work))
