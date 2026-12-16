# Venture Kit backlog

Living list of known gaps and next improvements. Priority: P1 breaks setup or safety · P2 costs CEO time · P3 polish.
Add evidence to existing items instead of duplicating. `/venture-kit:improve-kit` maintains this file.

| # | Priority | Item | Evidence / why | Status |
| --- | --- | --- | --- | --- |
| 1 | P1 | Run one real judgment stage end to end on ColePC (runner → `claude -p` → run-stage → gate) | Only the failure path was tested in v0.1: the build container has no Claude login. Mechanical stages, contracts, runner auth, kill switch, guard hook and n8n JSON generation all passed. | Open |
| 2 | P1 | Import the generated n8n workflows into n8n 3.x and fix any node-parameter drift | Workflow JSON is generated, not yet imported; n8n node versions change between releases | Open |
| 3 | P1 | Confirm the hook command works on Windows (`python` vs `py` launcher, Git Bash) | Hook uses `python`; tested on Linux only | Open |
| 4 | P2 | Real Red Media channel 1 adoption in Phase 2 (Dec 22–28) as the first true user | v0.1 tested on a dummy venture only | Open |
| 5 | P2 | `onboard` dry-run mode that shows the plan and files before writing | Faster CEO trust in what will be created | Open |
| 6 | P2 | Per-stage MCP config (`mcp:` in stages.yaml → `--mcp-config`) | Runner uses `--strict-mcp-config`; some judgment stages will need connectors | Open |
| 7 | P2 | Gate scores and first-pass rate rolled into the scorecard by a script, not by reading files | "Automate the repeatable" | Open |
| 8 | P2 | Runner as a proper Windows service with log rotation (NSSM or Task Scheduler XML) | Task Scheduler one-liner has no log capture | Open |
| 9 | P3 | Plugin icon (`.claude-plugin/icon.png`) | `claude plugin validate` warning | Open |
| 10 | P3 | Tests: pytest suite for worker_lib, guard, runner, scaffold, run in CI on the kit repo | Regression safety as the kit evolves | Open |
| 11 | P3 | Kit guide (`docs/kit.md`) regenerated from the Claude Doc on each release | Two copies can drift | Open |
