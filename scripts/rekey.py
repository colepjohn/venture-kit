"""Re-key passed stages after a change to HOW input hashes are computed (not to what they cover).

python scripts/rekey.py <job_id> --reason "<why>" [--dry-run]
Walks stages in order; for each passed judgment (J) stage whose stored input_hash differs from today's computation, stores
the new key and logs old -> new in ledger/rekey.log. Use ONLY when the hashing scheme changed and the content
is shown to be unchanged (e.g. fact-verify still passes on re-fetched text). Never to skip a real upstream change.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worker_lib import ROOT, feedback_pending, hash_files, input_hash, load_stages, now, stage_dir, upstream, write_atomic  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("job")
ap.add_argument("--reason", required=True)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
log = ROOT / "ledger" / "rekey.log"
for sd in load_stages():
    out = stage_dir(a.job, sd["name"]) / "output.json"
    if not out.exists():
        continue
    doc = json.loads(out.read_text(encoding="utf-8"))
    if doc.get("status") != "passed" or sd.get("kind") != "J":  # M stages just re-run (cheap, deterministic)
        continue
    if feedback_pending(a.job, sd["name"]):  # rewriting the output would hide a revision request
        print(f"{sd['name']}: skipped, feedback.json is waiting for an answer")
        continue
    key = input_hash(upstream(a.job, sd["name"])[0], hash_files(sd, a.job))
    if key == doc.get("input_hash"):
        continue
    print(f"{sd['name']}: {str(doc.get('input_hash'))[:12]} -> {key[:12]}")
    if not a.dry_run:
        old, doc["input_hash"] = doc.get("input_hash"), key
        write_atomic(out, doc)
        with log.open("a", encoding="utf-8") as f:
            f.write(f"{now()}\t{a.job}\t{sd['name']}\t{str(old)[:12]} -> {key[:12]}\t{a.reason}\n")
