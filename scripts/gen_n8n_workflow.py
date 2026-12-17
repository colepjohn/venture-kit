"""Generate n8n workflow JSON from pipeline/stages.yaml into orchestration/workflows/.

Writes:
  pipeline.json   Manual + Schedule trigger -> make job_id -> one HTTP Request per stage to the runner
                  (3 tries, 5 s apart: n8n's maximum wait) -> IF status == passed, else Stop and Error.
  heartbeat.json  Every 15 min GET /health on the runner; errors go to the error workflow.
  errors.json     Error Trigger -> notify (placeholder HTTP node: point it at your alert channel).

Ids are derived from the venture slug, so importing again updates the same workflows instead of duplicating them.
Import (workflows and the "venture-runner" runner-token credential): python scripts/n8n_sync.py import
Usage: python scripts/gen_n8n_workflow.py [--cron "0 9 * * 1,4"]
"""
import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worker_lib import ROOT, load_stages, runtime  # noqa: E402

RUNNER = f"http://host.docker.internal:{runtime()['runner_port']}"
NS = uuid.UUID("6f0c5a4e-7a53-4c53-9d0f-5b1f1a0c7e11")


def stable_id(*parts: str) -> str:
    return uuid.uuid5(NS, ":".join(parts)).hex[:16]


def venture_slug() -> str:
    import yaml
    return yaml.safe_load((ROOT / "pipeline" / "stages.yaml").read_text(encoding="utf-8")).get("venture", "venture")


def cred_ref(venture: str) -> dict:
    return {"httpHeaderAuth": {"id": stable_id(venture, "credential"), "name": "venture-runner"}}


def node(name, typ, version, params, pos, **extra):
    n = {"id": str(uuid.uuid5(NS, name)), "name": name, "type": typ, "typeVersion": version,
         "position": pos, "parameters": params}
    n.update(extra)
    return n


def pipeline(cron: str, venture: str) -> dict:
    nodes, conns = [], {}

    def link(a, b, idx=0):
        conns.setdefault(a, {"main": []})
        while len(conns[a]["main"]) <= idx:
            conns[a]["main"].append([])
        conns[a]["main"][idx].append({"node": b, "type": "main", "index": 0})

    nodes.append(node("Manual start", "n8n-nodes-base.manualTrigger", 1, {}, [0, 0]))
    nodes.append(node("Schedule", "n8n-nodes-base.scheduleTrigger", 1.2,
                      {"rule": {"interval": [{"field": "cronExpression", "expression": cron}]}}, [0, 200]))
    nodes.append(node("New job id", "n8n-nodes-base.code", 2, {
        "jsCode": "const d = new Date().toISOString().slice(0,16).replace(/[-:T]/g,'');\n"
                  f"return [{{ json: {{ job_id: `{venture}-${{d}}`.toLowerCase() }} }}];"}, [250, 100]))
    link("Manual start", "New job id")
    link("Schedule", "New job id")
    prev, x = "New job id", 500
    for s in load_stages():
        run = f"Run {s['name']}"
        chk = f"Passed {s['name']}?"
        stop = f"Stop {s['name']}"
        nodes.append(node(run, "n8n-nodes-base.httpRequest", 4.2, {
            "method": "POST", "url": f"{RUNNER}/run",
            "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth",
            "sendBody": True, "specifyBody": "json",
            "jsonBody": "={{ JSON.stringify({ job_id: $('New job id').item.json.job_id, stage: '"
                        + s["name"] + "' }) }}",
            "options": {"timeout": int(s.get("timeout_s", 1800)) * 1000 + 60000}},
            [x, 100], credentials=cred_ref(venture), retryOnFail=True, maxTries=3, waitBetweenTries=5000))
        nodes.append(node(chk, "n8n-nodes-base.if", 2, {
            "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                           "conditions": [{"leftValue": "={{ $json.status }}", "rightValue": "passed",
                                           "operator": {"type": "string", "operation": "equals"}}],
                           "combinator": "and"}}, [x + 250, 100]))
        nodes.append(node(stop, "n8n-nodes-base.stopAndError", 1, {
            "errorMessage": f"={{{{ 'Stage {s['name']} ended with status ' + $json.status + ' (needs CEO or retry)' }}}}"},
            [x + 500, 300]))
        link(prev, run)
        link(run, chk)
        link(chk, stop, idx=1)
        prev, x = chk, x + 500
    return {"id": stable_id(venture, "pipeline"), "name": f"{venture} pipeline", "nodes": nodes, "connections": conns,
            "settings": {"executionOrder": "v1", "errorWorkflow": stable_id(venture, "errors")}, "active": False}


def heartbeat(venture: str) -> dict:
    nodes = [
        node("Every 15 min", "n8n-nodes-base.scheduleTrigger", 1.2,
             {"rule": {"interval": [{"field": "minutes", "minutesInterval": 15}]}}, [0, 0]),
        node("Runner health", "n8n-nodes-base.httpRequest", 4.2, {"url": f"{RUNNER}/health"}, [250, 0],
             retryOnFail=True, maxTries=2, waitBetweenTries=5000),
    ]
    return {"id": stable_id(venture, "heartbeat"), "name": f"{venture} heartbeat", "nodes": nodes,
            "connections": {"Every 15 min": {"main": [[{"node": "Runner health", "type": "main", "index": 0}]]}},
            "settings": {"executionOrder": "v1", "errorWorkflow": stable_id(venture, "errors")}, "active": False}


def errors(venture: str) -> dict:
    nodes = [
        node("On error", "n8n-nodes-base.errorTrigger", 1, {}, [0, 0]),
        node("Alert CEO", "n8n-nodes-base.httpRequest", 4.2, {
            "method": "POST", "url": "https://REPLACE-WITH-ALERT-WEBHOOK",
            "sendBody": True, "specifyBody": "json",
            "jsonBody": "={{ JSON.stringify({ text: `🔴 ${$json.workflow.name}: ${$json.execution.error.message}` }) }}"},
            [250, 0]),
    ]
    return {"id": stable_id(venture, "errors"), "name": f"{venture} errors", "nodes": nodes,
            "connections": {"On error": {"main": [[{"node": "Alert CEO", "type": "main", "index": 0}]]}},
            "settings": {"executionOrder": "v1"}, "active": False}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cron", default="0 9 * * 1,4", help="pipeline schedule (n8n timezone)")
    a = ap.parse_args()
    venture = venture_slug()
    out = ROOT / "orchestration" / "workflows"
    out.mkdir(parents=True, exist_ok=True)
    for fname, wf in (("pipeline.json", pipeline(a.cron, venture)), ("heartbeat.json", heartbeat(venture)),
                      ("errors.json", errors(venture))):
        (out / fname).write_text(json.dumps(wf, indent=2), encoding="utf-8")
        print(f"wrote {out / fname}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
