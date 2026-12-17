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


def runtime() -> dict:
    """Ports from config/runtime.yaml. Ventures scaffolded before v0.3.0 have no such file and keep the defaults."""
    p = ROOT / "config" / "runtime.yaml"
    return {"runner_port": 8765, "n8n_port": 5678,
            **((yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.exists() else {})}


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
    """Payloads of earlier stages that have passed, keyed by stage name.

    If the stage lists `inputs:` in stages.yaml, only those stages are returned (and hashed), so an edit to an
    unrelated upstream stage does not invalidate (or re-bill) this one.
    """
    names = [s["name"] for s in load_stages()]
    wanted = stage_def(stage).get("inputs") or names[: names.index(stage)]
    out, paths = {}, []
    for name in wanted:
        p = stage_dir(job_id, name) / "output.json"
        if p.exists():
            doc = json.loads(p.read_text(encoding="utf-8"))
            if doc.get("status") == "passed":
                out[name] = doc.get("payload", {})
                paths.append(p.relative_to(ROOT).as_posix())
    return out, paths


def missing_inputs(job_id: str, stage: str, up: dict) -> list[str]:
    """Stages named in `inputs:` (or `requires:`) that have not passed."""
    sd = stage_def(stage)
    need = sd.get("requires", sd.get("inputs", []))
    return [n for n in need if n not in up]


TIMESTAMP = re.compile(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d")


def stable(obj):
    """Drop volatile fields before hashing: `*_at` keys that hold a timestamp, and keys starting with `volatile_`.
    A re-fetch that returns the same content then leaves every downstream stage fresh. Other `*_at` values
    (cut_at: 12.5) are real content and stay in the key."""
    if isinstance(obj, dict):
        return {k: stable(v) for k, v in obj.items() if not (
            k.startswith("volatile_") or (k.endswith("_at") and isinstance(v, str) and TIMESTAMP.match(v)))}
    if isinstance(obj, list):
        return [stable(v) for v in obj]
    return obj


def input_hash(obj: dict, files: list[str] | None = None) -> str:
    h = hashlib.sha256(json.dumps(stable(obj), sort_keys=True).encode())
    for f in files or []:
        p = ROOT / f
        h.update(f.encode())
        data = p.read_bytes() if p.exists() else b"<missing>"
        h.update(data if b"\0" in data else data.replace(b"\r\n", b"\n"))  # same key for Windows and Linux checkouts
    return h.hexdigest()


def hash_files(sd: dict, job_id: str) -> list[str]:
    """`hash_files:` from stages.yaml ("{job}" -> job id, e.g. jobs/{job}.yaml), plus the stage's own worker
    script: a fixed worker re-runs its stage instead of skipping on a stale "already done"."""
    files = [f.replace("{job}", job_id) for f in sd.get("hash_files", []) or []]
    if sd.get("worker"):
        files.append(sd["worker"])
    return files


def file_entry(path: Path) -> dict:
    """Asset record for payloads: binary outputs are referenced by path + sha256, never embedded."""
    data = Path(path).read_bytes()
    full, root = Path(path).resolve(), ROOT.resolve()
    rel = full.relative_to(root).as_posix() if full.is_relative_to(root) else str(path)
    return {"path": rel, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def assets_intact(payload: dict) -> bool:
    for a in payload.get("assets", []) or []:
        p = ROOT / a["path"]
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != a.get("sha256"):
            return False
    return True


def write_atomic(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def set_status(job_id: str, stage: str, status: str, note: str = "") -> None:
    write_atomic(stage_dir(job_id, stage) / "status.json", {"status": status, "note": note, "at": now()})


def write_feedback(job_id: str, target: str, source: str, items: list) -> None:
    """Hand findings back to the stage that must revise (read by run-stage and by workers)."""
    p = stage_dir(job_id, target) / "feedback.json"
    doc = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"rounds": []}
    doc["rounds"].append({"from": source, "at": now(), "items": items})
    write_atomic(p, doc)


def feedback_pending(job_id: str, stage: str) -> bool:
    """True when a later stage sent findings back after this stage last wrote its output: passed, but not done."""
    d = stage_dir(job_id, stage)
    fb, out = d / "feedback.json", d / "output.json"
    return fb.exists() and out.exists() and fb.stat().st_mtime_ns > out.stat().st_mtime_ns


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


class Result:
    """What a worker returns when the outcome is not a plain pass.

    status: passed | failed | blocked. findings: list of {where, problem, fix}. cost_usd: real spend of this run.
    """

    def __init__(self, payload: dict, status: str = "passed", findings: list | None = None, cost_usd: float = 0.0):
        self.payload, self.status, self.findings, self.cost_usd = payload, status, findings or [], cost_usd


TRANSIENT = (OSError, TimeoutError, ConnectionError)


def run_worker(stage: str, job_id: str, do_work: Callable[..., dict | Result]) -> int:
    """Run a mechanical stage idempotently.

    do_work(upstream) or do_work(upstream, ctx) returns a payload dict (= passed) or a Result.
    ctx = {"job_id", "stage", "dir"}. Same input hash + passed + assets intact -> skip.
    Failed/blocked outputs are still written (with findings) so the reviser can see them; if the stage has
    `revise: <stage>` in stages.yaml the findings also go to that stage's feedback.json.
    Retries only transient I/O errors, and never for `paid: true` stages.
    """
    start = time.time()
    sd = stage_def(stage)
    d = stage_dir(job_id, stage)
    out = d / "output.json"
    up, paths = upstream(job_id, stage)
    key = input_hash(up, hash_files(sd, job_id))
    if out.exists():
        prev = json.loads(out.read_text(encoding="utf-8"))
        if prev.get("input_hash") == key and prev.get("status") == "passed" and assets_intact(prev.get("payload", {})) \
                and not feedback_pending(job_id, stage):
            log(stage, job_id, "skip: already done for this input")
            return 0
    d.mkdir(parents=True, exist_ok=True)
    miss = missing_inputs(job_id, stage, up)
    if miss:
        set_status(job_id, stage, "blocked", f"upstream not passed: {miss}")
        log(stage, job_id, "blocked: upstream not passed", missing=miss)
        return 2
    set_status(job_id, stage, "running")
    ctx = {"job_id": job_id, "stage": stage, "dir": d}
    tries = 1 if sd.get("paid") else int(sd.get("max_tries", MAX_TRIES))
    for attempt in range(1, tries + 1):
        try:
            res = do_work(up, ctx) if do_work.__code__.co_argcount >= 2 else do_work(up)
            if not isinstance(res, Result):
                res = Result(res)
            payload = dict(res.payload)
            if res.findings:
                payload.setdefault("findings", res.findings)
            doc = {
                "job_id": job_id, "stage": stage, "version": 1, "status": res.status,
                "inputs": paths, "input_hash": key, "payload": payload,
                "decision_log": (d / "decision-log.md").relative_to(ROOT).as_posix(), "created_at": now(),
                "cost_usd": res.cost_usd,
            }
            validate(doc, stage)
            if not (d / "decision-log.md").exists():
                (d / "decision-log.md").write_text(
                    f"# {stage} · {job_id}\nMechanical stage; deterministic worker {sd.get('worker')}. "
                    f"Input hash {key[:12]}.\n", encoding="utf-8")
            if not (d / "plan.md").exists():
                (d / "plan.md").write_text(f"# Plan\nRun worker for {stage} on upstream {paths}.\n", encoding="utf-8")
            write_atomic(out, doc)
            set_status(job_id, stage, res.status, f"{len(res.findings)} findings" if res.findings else "")
            if res.status != "passed" and sd.get("revise"):
                write_feedback(job_id, sd["revise"], stage, res.findings)
            ledger(job_id, stage, "M", res.cost_usd, time.time() - start, res.status)
            log(stage, job_id, res.status, attempt=attempt, findings=len(res.findings))
            return 0 if res.status == "passed" else 1
        except ContractError as e:
            log(stage, job_id, "contract violation, not retrying", error=str(e))
            break
        except TRANSIENT as e:
            log(stage, job_id, "transient error", attempt=attempt, error=repr(e))
            if attempt < tries:
                time.sleep(2 ** attempt)
        except Exception as e:  # noqa: BLE001 - a bug, not a blip: fail fast
            log(stage, job_id, "worker error, not retrying", error=repr(e))
            break
    set_status(job_id, stage, "failed")
    ledger(job_id, stage, "M", 0.0, time.time() - start, "failed")
    return 1
