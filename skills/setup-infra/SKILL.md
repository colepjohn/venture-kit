---
name: setup-infra
description: Install, wire and verify a venture's runtime on Windows - repo, secrets, Claude headless, local runner, n8n in Docker, backups and alerts - and report a 🟢🟡🔴 health check. Use during onboarding, before Phase 3, or when something in the pipeline stops running.
argument-hint: "[check | runner | n8n | backups | all]"
---
# Set up and check infrastructure

Reference: Infrastructure section of `${CLAUDE_PLUGIN_ROOT}/docs/kit.md`. Run from the venture repo root.

## Always start with the check
`python scripts/check_infra.py` → show the scorecard. Fix 🔴 first. Never print or read secret values.

## Pieces (do only what the argument or the check calls for)
1. **Secrets**: `python "${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py" --target . --secrets-only` generates RUNNER_TOKEN and N8N_ENCRYPTION_KEY if missing. Tell the CEO to copy the n8n key into a password manager. Service API keys: the CEO types them into `secrets/.env`; you list which keys are needed and where to get each.
2. **Python env**: `python -m venv .venv` then `.venv\Scripts\pip install -r requirements.txt` (Windows) or `.venv/bin/pip` elsewhere.
3. **Runner**: test with `python scripts/runner.py` in the background and `curl http://127.0.0.1:8765/health`. Make it persistent on Windows with Task Scheduler (run in PowerShell, as the CEO's user so Claude's login works):
   `schtasks /Create /TN "<slug>-runner" /SC ONLOGON /RL LIMITED /TR "\"<repo>\.venv\Scripts\python.exe\" \"<repo>\scripts\runner.py\""`
4. **n8n** (Phase 3+, needs Docker Desktop): `cd orchestration && docker compose up -d`; CEO opens http://localhost:5678 and creates the owner account, then creates a Header Auth credential named `venture-runner` (Name `Authorization`, Value `Bearer <RUNNER_TOKEN>`; the CEO copies the token from `secrets/.env` themself). Then `python scripts/gen_n8n_workflow.py --cron "<cron>"` and `docker compose exec n8n n8n import:workflow --separate --input=/backup/workflows`. Open each workflow once to confirm nodes loaded; activate pipeline, heartbeat and errors. Point the errors workflow's alert node at the CEO's alert webhook.
5. **Backups**: add an n8n schedule (nightly) that runs `n8n export:workflow --all --separate --output=/backup/workflows`; then commit and push the repo (a Desktop scheduled task or Task Scheduler job running `git add -A && git commit -m "nightly" && git push`). Weekly: copy the `n8n_data` volume (`docker run --rm -v n8n_data:/d -v %cd%\archive:/b alpine tar czf /b/n8n_data-<date>.tgz -C /d .`).
6. **Power**: remind the CEO to set sleep to Never while plugged in, and Docker Desktop to start at sign-in.

## Finish
Re-run the check and post the scorecard with any CEO-only steps left as a checklist. Log a T12 decision for any deviation from the guide.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
