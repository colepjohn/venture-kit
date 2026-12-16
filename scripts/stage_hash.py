"""Print the input_hash a stage's output.json must carry: python scripts/stage_hash.py <job_id> <stage>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worker_lib import hash_files, input_hash, stage_def, upstream  # noqa: E402

job, stage = sys.argv[1], sys.argv[2]
up, paths = upstream(job, stage)
print(input_hash(up, hash_files(stage_def(stage), job)))
