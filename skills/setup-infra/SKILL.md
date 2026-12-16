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
2. **Python env**: `py -3.12 -m venv .venv` then `.venv\Scripts\pip install -r requirements.txt` (Windows; plain `python` may be an older version) or `python3 -m venv .venv` and `.venv/bin/pip` elsewhere. Start the runner with the `.venv` Python: stages then use the same one.
3. **Runner**: test with `python scripts/runner.py` in the background and `curl http://127.0.0.1:8765/health`. Make it persistent on Windows with Task Scheduler (run in PowerShell, as the CEO's user so Claude's login works):
   `schtasks /Create /TN "<slug>-runner" /SC ONLOGON /RL LIMITED /TR "\"<repo>\.venv\Scripts\python.exe\" \"<repo>\scripts\runner.py\""`
4. **n8n** (Phase 3+, needs Docker Desktop): `cd orchestration && docker compose up -d`, then from the repo root `python scripts/gen_n8n_workflow.py --cron "<cron>"` and `python scripts/n8n_sync.py import`. That loads the workflows and creates the `venture-runner` credential from `secrets/.env` without showing the token; run it again after any pipeline change (same ids, no duplicates), then publish the workflows again, because an import switches live ones off. CEO: open http://localhost:5678, create the owner account, put the alert webhook in the errors workflow's alert node, then publish errors, pipeline and heartbeat. If port 5678 is taken, another venture's n8n is running: change the port in the compose file.
5. **Backups**: nightly Task Scheduler job on the host: `python scripts/n8n_sync.py export` (workflows to `orchestration/backup/`), then `git add -A && git commit -m "nightly" && git push`. n8n cannot do this itself because its Execute Command node is disabled. Weekly, in PowerShell: copy the data volume with `docker run --rm -v <compose project>_n8n_data:/d:ro alpine tar czf - -C /d . ` redirected to a dated file in a folder outside git (find the volume name with `docker volume ls`).
6. **Power**: remind the CEO to set sleep to Never while plugged in, and Docker Desktop to start at sign-in.

## Finish
Re-run the check and post the scorecard with any CEO-only steps left as a checklist. Log a T12 decision for any deviation from the guide.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
