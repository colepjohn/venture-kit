# Venture Kit backlog

Living list of known gaps and next improvements. Priority: P1 breaks setup or safety · P2 costs CEO time · P3 polish.
Add evidence to existing items instead of duplicating. `/venture-kit:improve-kit` maintains this file.

| # | Priority | Item | Evidence / why | Status |
| --- | --- | --- | --- | --- |
| 1 | P1 | Run one real judgment stage end to end on ColePC (runner → `claude -p` → run-stage → gate) | 2026-12-16: passed on a dummy venture, by hand and from n8n. Fixes in v0.1.1. | Done (0.1.1) |
| 2 | P1 | Import the generated n8n workflows into n8n 3.x and fix any node-parameter drift | 2026-12-16: imported into n8n 3.6.4 and the pipeline workflow ran to success. Node versions all exist; newer ones are available (httpRequest 4.5, if 2.4). | Done (0.1.1) |
| 3 | P1 | Confirm the hook command works on Windows (`python` vs `py` launcher, Git Bash) | 2026-12-16: the hook runs and blocks in live sessions. 12 of 31 sample cases slipped through in v0.1.0; all pass in v0.1.1 (`tests/test_guard.py`). | Done (0.1.1) |
| 4 | P2 | Real Red Media channel 1 adoption in Phase 2 (Dec 22–28) as the first true user | v0.1 tested on a dummy venture only | Open |
| 5 | P2 | `onboard` dry-run mode that shows the plan and files before writing | Faster CEO trust in what will be created | Open |
| 6 | P2 | Per-stage MCP config (`mcp:` in stages.yaml → `--mcp-config`) | Runner uses `--strict-mcp-config`; some judgment stages will need connectors | Open |
| 7 | P2 | Gate scores and first-pass rate rolled into the scorecard by a script, not by reading files | "Automate the repeatable" | Open |
| 8 | P2 | Runner as a proper Windows service with log rotation (NSSM or Task Scheduler XML) | Task Scheduler one-liner has no log capture | Open |
| 9 | P3 | Plugin icon (`.claude-plugin/icon.png`) | `claude plugin validate` warning | Open |
| 10 | P3 | Tests: pytest suite for worker_lib, runner, scaffold, run in CI on the kit repo | Guard covered in v0.1.1 (`tests/test_guard.py`); the rest is open | Partly done |
| 11 | P3 | Kit guide (`docs/kit.md`) regenerated from the Claude Doc on each release | Two copies can drift | Open |
| 12 | P1 | Test on ColePC what v0.1.1 did not: runner as a Task Scheduler job at logon, published schedules, heartbeat and error alerts firing, export/restore from a backup | Needs a real venture, the n8n owner login and an alert webhook | Open |
| 13 | P2 | Decide whether the secrets hook should act only inside venture repos | Installed for the whole user account, it blocks `.env` access for Claude in every project on the PC, not just ventures | Open, CEO's call |
| 14 | P2 | Support two ventures on one PC: per-venture runner and n8n ports, compose project name | Ports 8765 and 5678 and the compose project name `orchestration` are fixed, so a second venture would collide with the first | Open |
| 15 | P2 | n8n job ids are per minute, so two starts in the same minute share a job | `New job id` code node uses a timestamp cut to minutes | Open |
