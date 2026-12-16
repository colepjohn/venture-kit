---
name: run-stage
description: Run one judgment (J) stage of the venture pipeline for one job - read inputs, follow the owning role card, write plan, output.json and decision log, then get it gated. Called headless by the runner and n8n; also usable by hand.
argument-hint: "<stage> <job_id>"
---
# Run one judgment stage

Arguments: `$ARGUMENTS` = `<stage> <job_id>`. Work from the venture repo root. This often runs unattended (`claude -p`), so never ask questions: if blocked, write status `blocked` with the reason and stop. Unattended, the only shell commands allowed are `python scripts/...` and `python pipeline/workers/...`: use Read, Glob and Grep to look at files, never `cat`, `git`, `python -c` or PowerShell.

1. Look up the stage in `pipeline/stages.yaml`. If it is missing or kind M, write nothing and stop with an error line.
2. Run `python scripts/stage_input.py <stage> <job_id>`. It prints `inputs`, `input_hash` (incl. the stage's `hash_files`, the same key the orchestrator checks), `created_at` and `already_passed`. If `already_passed` is true, stop: already done (idempotent). Folder for everything below: `runs/<job_id>/<stage>/`.
3. Read: the owner's role card `.claude/agents/<owner>.md`, `pipeline/prompts/<stage>.md`, the unit bible if any, `docs/what-works.md`, the upstream outputs named in the stage's `inputs:` (all earlier passed stages if none), and `runs/<job_id>/<stage>/feedback.json` if it exists: answer every item from its latest round in the decision log. Read nothing else unless the prompt says so.
4. Write `plan.md` (goal, steps, inputs, tools, success test).
5. Do the work as the owner role. Use scripts for anything mechanical.
6. Write `decision-log.md`: each non-obvious choice, options, evidence, why; end with "What I'd improve".
7. Write `output.json` with the envelope: job_id, stage, version 1, status `needs_review`, inputs, input_hash and created_at copied from step 2, `names_real_party` (true if it names a real person or company), payload (matches `contracts/<stage>.schema.json`), decision_log path.
8. Validate: `python scripts/validate_contracts.py runs/<job_id>/<stage>/output.json`. Fix until OK.
9. Verdict stages (owner legal or any payload with `verdict`): `red` → status `blocked`, `yellow` → `passed` with `conditions[]`, `green` → `passed`.
10. Gate: if the stage has `gate:`, run that agent (quality-gatekeeper or risk-reviewer) as a subagent with the output, its rubric `pipeline/gates/<stage>.md`, plan and decision log. It returns scores. Put them in `gate` (with `score` as a number; the runner rejects a gated pass under 8) and set status `passed` (avg ≥ 8, none < 6) or `failed` with notes, and record the notes with the Write tool in `feedback.json` as `{"rounds": [{"from": "<stage>", "at": "<created_at>", "items": [...]}]}`, adding a round if the file exists: in this stage's folder, or, if the stage has `revise: <target>` in stages.yaml, in `runs/<job_id>/<target>/`. Write `output.json` after your own stage's `feedback.json`, because newer feedback means "revise again". One revision round is allowed on fail; a second fail stays `failed` for escalation. Stages without a gate end `passed`, except verdict stages (step 9).
11. Final line of your reply: `STAGE <stage> <job_id> <status>`.

## Close out (every run)
Unattended runs: only append a feedback row when something actually got in the way (missing input, unclear prompt, contract friction). Otherwise skip steps 2-3.
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
