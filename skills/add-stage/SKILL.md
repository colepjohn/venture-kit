---
name: add-stage
description: Add or wrap a pipeline stage - contract (JSON Schema), worker script or judgment prompt, gate rubric, stages.yaml entry and regenerated n8n workflow. Use when designing the pipeline or wrapping an existing script during migration.
argument-hint: "<stage-name> <J|M> [owner role]"
---
# Add a pipeline stage

1. Decide J or M. Default to M: if the step has no judgment, it is a script. Write one line in the decision log on why.
2. Contract: `contracts/<stage>.schema.json` describing only the payload (the envelope is shared). Required fields, types, min lengths. Run `python scripts/validate_contracts.py --schemas`.
3. M stage: `pipeline/workers/<stage_with_underscores>.py` from `pipeline/workers/example_transform.py`: a pure `do_work(upstream) -> payload` plus `run_worker(...)`. Idempotent, no network writes without the gate, limits read from config.
   J stage: `pipeline/prompts/<stage>.md` - which role card to follow, which inputs, what payload to produce. The `run-stage` skill uses it.
4. Gate: `pipeline/gates/<stage>.md` (T11) if output quality matters; set `gate:` in stages.yaml.
5. Register in `pipeline/stages.yaml` at the right position: name, kind, owner, worker or prompt, contract, gate, timeout_s.
6. Test: create a test job id, run the stage (`python pipeline/workers/<x>.py <job>` or `/venture-kit:run-stage <stage> <job>`), then `python scripts/validate_contracts.py --job <job>`.
7. If n8n is in use: `python scripts/gen_n8n_workflow.py` and re-import. Commit with a T12 record if the design was non-obvious.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
