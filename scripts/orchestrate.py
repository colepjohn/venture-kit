"""Deterministic job orchestrator: walks pipeline/stages.yaml in order for one job.

Usage:
  python scripts/orchestrate.py <job_id>              # run M stages until the next J stage, a failure or the end
  python scripts/orchestrate.py <job_id> --status     # table of every stage: status, fresh/stale, loops
  python scripts/orchestrate.py <job_id> --archive    # copy plans, logs, gate notes, outputs to ledger/jobs/<job>/
  python scripts/orchestrate.py <job_id> --until <stage>

Rules:
- A stage is done when output.json is `passed` and its input_hash matches the current upstream (else stale).
- M stages run here (python <worker> <job>). J stages are never run here: it prints the command for the
  agent or the runner (`/venture-kit:run-stage <stage> <job>`) and exits 3.
- A stage that is `failed` with `revise: <stage>` sends work back to that stage (feedback.json is already
  written by the worker or gate). At most `max_loops` (default 2) revision loops per stage, then it exits 4
  (escalate to the unit lead).
- `blocked` stops the job (exit 5). A legal `red` verdict is `blocked`.
Exit codes: 0 done, 1 failed, 3 needs a J stage, 4 escalate, 5 blocked, 6 stage not built.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worker_lib import ROOT, hash_files, input_hash, load_stages, stage_dir, upstream, write_atomic  # noqa: E402

ARCHIVE_FILES = ("plan.md", "decision-log.md", "feedback.json", "status.json", "gate.md", "output.json", "review.md")
MAX_ARCHIVE_BYTES = 400_000


def state(job: str, s: dict) -> tuple[str, bool]:
    out = stage_dir(job, s["name"]) / "output.json"
    if not out.exists():
        return "pending", False
    doc = json.loads(out.read_text(encoding="utf-8"))
    up, _ = upstream(job, s["name"])
    fresh = doc.get("input_hash") == input_hash(up, hash_files(s, job))
    return doc.get("status", "pending"), fresh


def loops_file(job: str) -> Path:
    return ROOT / "runs" / job / "loops.json"


def bump_loop(job: str, stage: str) -> int:
    p = loops_file(job)
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    d[stage] = d.get(stage, 0) + 1
    write_atomic(p, d)
    return d[stage]


def status_table(job: str) -> None:
    loops = json.loads(loops_file(job).read_text(encoding="utf-8")) if loops_file(job).exists() else {}
    print(f"{'#':>2}  {'stage':<16} {'kind':<4} {'status':<12} {'fresh':<5} loops")
    for i, s in enumerate(load_stages()):
        st, fresh = state(job, s)
        print(f"{i:>2}  {s['name']:<16} {s['kind']:<4} {st:<12} {'yes' if fresh else '-':<5} {loops.get(s['name'], 0)}")


def archive(job: str) -> None:
    dest = ROOT / "ledger" / "jobs" / job
    n = 0
    for s in load_stages():
        d = stage_dir(job, s["name"])
        for f in ARCHIVE_FILES:
            p = d / f
            if p.exists() and p.stat().st_size <= MAX_ARCHIVE_BYTES:
                (dest / s["name"]).mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest / s["name"] / f)
                n += 1
        for extra in s.get("archive", []):  # e.g. script.md
            p = d / extra
            if p.exists() and p.stat().st_size <= MAX_ARCHIVE_BYTES:
                (dest / s["name"]).mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest / s["name"] / extra)
                n += 1
    print(f"archived {n} files to {dest.relative_to(ROOT)}")


def run(job: str, until: str | None) -> int:
    for s in load_stages():
        name = s["name"]
        st, fresh = state(job, s)
        if st == "passed" and fresh:
            if name == until:
                return 0
            continue
        if st == "blocked":
            print(f"BLOCKED at {name}: see runs/{job}/{name}/ (status.json, output.json)")
            return 5
        if st == "failed" and s.get("revise") and fresh:  # same input failed before: send back; changed input: re-run
            n = bump_loop(job, name)
            if n > int(s.get("max_loops", 2)):
                print(f"ESCALATE: {name} failed {n - 1} revision loops; unit lead decides")
                return 4
            target = s["revise"]
            print(f"REVISE: {name} failed; feedback is in runs/{job}/{target}/feedback.json")
            print(f"NEXT: /venture-kit:run-stage {target} {job}")
            return 3
        if s["kind"] == "J":
            why = "stale (upstream changed)" if st == "passed" else st
            print(f"NEXT: /venture-kit:run-stage {name} {job}    ({why})")
            return 3
        if s.get("status") == "stub" or not (ROOT / s["worker"]).exists():
            print(f"NOT BUILT: {name} (status stub in stages.yaml); build it with /venture-kit:add-stage")
            return 6
        print(f"RUN: {name}", flush=True)
        rc = subprocess.run([sys.executable, str(ROOT / s["worker"]), job], cwd=ROOT).returncode
        st, _ = state(job, s)
        if st != "passed":
            return run(job, until) if s.get("revise") and st == "failed" else (5 if st == "blocked" else 1)
        if name == until:
            return 0
    print("DONE: every stage passed and is fresh")
    return 0


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    job = argv[0]
    if "--status" in argv:
        status_table(job)
        return 0
    if "--archive" in argv:
        archive(job)
        return 0
    until = argv[argv.index("--until") + 1] if "--until" in argv else None
    return run(job, until)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
