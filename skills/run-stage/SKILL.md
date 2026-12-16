---
name: run-stage
description: Run one judgment (J) stage of the venture pipeline for one job - read inputs, follow the owning role card, write plan, output.json and decision log, then get it gated. Called headless by the runner and n8n; also usable by hand.
argument-hint: "<stage> <job_id>"
---
# Run one judgment stage

Arguments: `$ARGUMENTS` = `<stage> <job_id>`. Work from the venture repo root. This often runs unattended (`claude -p`), so never ask questions: if blocked, write status `blocked` with the reason and stop.

1. Look up the stage in `pipeline/stages.yaml`. If it is missing or kind M, write nothing and stop with an error line.
2. Folder: `runs/<job_id>/<stage>/`. If `output.json` exists with status `passed` and its `input_hash` matches the current upstream, stop: already done (idempotent).
3. Read: the owner's role card `.claude/agents/<owner>.md`, `pipeline/prompts/<stage>.md`, the unit bible if any, `docs/what-works.md`, and every upstream `runs/<job_id>/*/output.json` with status passed. Read nothing else unless the prompt says so.
4. Write `plan.md` (goal, steps, inputs, tools, success test).
5. Do the work as the owner role. Use scripts for anything mechanical.
6. Write `decision-log.md`: each non-obvious choice, options, evidence, why; end with "What I'd improve".
7. Write `output.json` with the envelope: job_id, stage, version 1, status `needs_review`, inputs (upstream paths), input_hash (sha256 of the upstream payloads as sorted JSON; `python -c` with worker_lib.input_hash is fine), payload (matches `contracts/<stage>.schema.json`), decision_log path, created_at (UTC ISO).
8. Validate: `python scripts/validate_contracts.py runs/<job_id>/<stage>/output.json`. Fix until OK.
9. Gate: if the stage has `gate:`, run that agent (quality-gatekeeper or risk-reviewer) as a subagent with the output, its rubric `pipeline/gates/<stage>.md`, plan and decision log. It returns scores. Put them in `gate` and set status `passed` (avg ≥ 8, none < 6) or `failed` with notes. One revision round is allowed on fail; a second fail stays `failed` for escalation. Stages without a gate end `passed`.
10. Final line of your reply: `STAGE <stage> <job_id> <status>`.

## Close out (every run)
Unattended runs: only append a feedback row when something actually got in the way (missing input, unclear prompt, contract friction). Otherwise skip steps 2-3.
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
