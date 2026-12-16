"""Shared helpers for venture pipeline stages: contracts, idempotency, atomic writes, retries, ledger.

Used by mechanical workers (pipeline/workers/*.py) and by the runner. Standard library + pyyaml + jsonschema.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Callable

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(os.environ.get("VENTURE_ROOT", Path(__file__).resolve().parents[1]))
MAX_TRIES = 3
JOB_ID = re.compile(r"[a-z0-9][a-z0-9-]{2,80}")  # same rule as contracts/_envelope.schema.json


class ContractError(Exception):
    pass


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def load_stages() -> list[dict]:
    data = yaml.safe_load((ROOT / "pipeline" / "stages.yaml").read_text(encoding="utf-8"))
    return data.get("stages", [])


def stage_def(name: str) -> dict:
    for s in load_stages():
        if s["name"] == name:
            return s
    raise ContractError(f"stage '{name}' is not in pipeline/stages.yaml")


def stage_dir(job_id: str, stage: str) -> Path:
    if not JOB_ID.fullmatch(job_id):  # also keeps "../" out of every path built from a job id
        raise ContractError(f"bad job_id {job_id!r}: use 3-81 characters a-z, 0-9 and -")
    return ROOT / "runs" / job_id / stage


def _schema(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validate(doc: dict, stage: str) -> None:
    """Validate the envelope and the stage payload. Raises ContractError listing every problem."""
    errors = []
    env = Draft202012Validator(_schema(ROOT / "contracts" / "_envelope.schema.json"))
    errors += [f"envelope: {e.message}" for e in env.iter_errors(doc)]
    contract = stage_def(stage).get("contract")
    if contract:
        payload_v = Draft202012Validator(_schema(ROOT / contract))
        errors += [f"payload: {e.message}" for e in payload_v.iter_errors(doc.get("payload", {}))]
    if doc.get("stage") != stage:
        errors.append(f"envelope: stage is '{doc.get('stage')}', expected '{stage}'")
    if errors:
        raise ContractError("; ".join(errors))


def upstream(job_id: str, stage: str) -> tuple[dict, list[str]]:
    """Payloads of every earlier stage that has passed, keyed by stage name."""
    names = [s["name"] for s in load_stages()]
    out, paths = {}, []
    for name in names[: names.index(stage)]:
        p = stage_dir(job_id, name) / "output.json"
        if p.exists():
            doc = json.loads(p.read_text(encoding="utf-8"))
            if doc.get("status") == "passed":
                out[name] = doc.get("payload", {})
                paths.append(p.relative_to(ROOT).as_posix())
    return out, paths


def input_hash(obj: dict) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def write_atomic(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    tmp.replace(path)


def set_status(job_id: str, stage: str, status: str, note: str = "") -> None:
    write_atomic(stage_dir(job_id, stage) / "status.json", {"status": status, "note": note, "at": now()})


def ledger(job_id: str, stage: str, kind: str, cost: float, duration: float, status: str) -> None:
    p = ROOT / "ledger" / "costs.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    new = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "job_id", "stage", "kind", "cost_usd", "duration_s", "status"])
        w.writerow([now(), job_id, stage, kind, f"{cost:.4f}", f"{duration:.1f}", status])


def log(stage: str, job_id: str, msg: str, **kw) -> None:
    print(json.dumps({"at": now(), "stage": stage, "job": job_id, "msg": msg, **kw}), file=sys.stderr)


def run_worker(stage: str, job_id: str, do_work: Callable[[dict], dict]) -> int:
    """Idempotent mechanical stage: same upstream input -> skip; else compute, validate, write atomically."""
    start = time.time()
    d = stage_dir(job_id, stage)
    out = d / "output.json"
    up, paths = upstream(job_id, stage)
    key = input_hash(up)
    if out.exists():
        prev = json.loads(out.read_text(encoding="utf-8"))
        if prev.get("input_hash") == key and prev.get("status") == "passed":
            log(stage, job_id, "skip: already done for this input")
            return 0
    set_status(job_id, stage, "running")
    d.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, MAX_TRIES + 1):
        try:
            payload = do_work(up)
            doc = {
                "job_id": job_id, "stage": stage, "version": 1, "status": "passed",
                "inputs": paths, "input_hash": key, "payload": payload,
                "decision_log": (d / "decision-log.md").relative_to(ROOT).as_posix(), "created_at": now(),
            }
            validate(doc, stage)
            if not (d / "decision-log.md").exists():
                (d / "decision-log.md").write_text(
                    f"# {stage} · {job_id}\nMechanical stage; deterministic worker {stage_def(stage).get('worker')}. "
                    f"Input hash {key[:12]}.\n", encoding="utf-8")
            if not (d / "plan.md").exists():
                (d / "plan.md").write_text(f"# Plan\nRun worker for {stage} on upstream {paths}.\n", encoding="utf-8")
            write_atomic(out, doc)
            set_status(job_id, stage, "passed")
            ledger(job_id, stage, "M", 0.0, time.time() - start, "passed")
            log(stage, job_id, "passed", attempt=attempt)
            return 0
        except ContractError as e:
            log(stage, job_id, "contract violation, not retrying", error=str(e))
            break
        except Exception as e:  # transient: retry with backoff
            log(stage, job_id, "retry", attempt=attempt, error=repr(e))
            time.sleep(2 ** attempt)
    set_status(job_id, stage, "failed")
    ledger(job_id, stage, "M", 0.0, time.time() - start, "failed")
    return 1
