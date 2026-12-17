# Venture Kit backlog

Living list of known gaps and next improvements. Priority: P1 breaks setup or safety · P2 costs CEO time · P3 polish.
Add evidence to existing items instead of duplicating. `/venture-kit:improve-kit` maintains this file.

| # | Priority | Item | Evidence / why | Status |
| --- | --- | --- | --- | --- |
| 1 | P1 | Run one real judgment stage end to end on ColePC (runner → `claude -p` → run-stage → gate) | 2026-12-16: passed on a dummy venture, by hand and from n8n. Fixes in v0.1.1. | Done (0.1.1) |
| 2 | P1 | Import the generated n8n workflows into n8n 3.x and fix any node-parameter drift | 2026-12-16: imported into n8n 3.6.4 and the pipeline workflow ran to success. Node versions all exist; newer ones are available (httpRequest 4.5, if 2.4). | Done (0.1.1) |
| 3 | P1 | Confirm the hook command works on Windows (`python` vs `py` launcher, Git Bash) | 2026-12-16: the hook runs and blocks in live sessions. 12 of 31 sample cases slipped through in v0.1.0; all pass in v0.1.1 (`tests/test_guard.py`). | Done (0.1.1) |
| 4 | P2 | Real Red Media channel 1 adoption in Phase 2 (Dec 22–28) as the first true user | 2026-12-16: Red Media migrated with `migrate` (M0–M5) in a cloud session; 26-stage pipeline built; LTCM pilot ran 22 stages to a 5-min draft. Findings → rows 16–27. | Done (v0.2.0) |
| 5 | P2 | `onboard` dry-run mode that shows the plan and files before writing | Faster CEO trust in what will be created | Open |
| 6 | P2 | Per-stage MCP config (`mcp:` in stages.yaml → `--mcp-config`) | Runner uses `--strict-mcp-config`; some judgment stages will need connectors | Open |
| 7 | P2 | Gate scores and first-pass rate rolled into the scorecard by a script, not by reading files | "Automate the repeatable" | Open |
| 8 | P2 | Runner as a proper Windows service with log rotation (NSSM or Task Scheduler XML) | Task Scheduler one-liner has no log capture | Open |
| 9 | P3 | Plugin icon (`.claude-plugin/icon.png`) | `claude plugin validate` warning | Open |
| 10 | P3 | Tests: run the suite in CI on the kit repo | `tests/test_guard.py` (v0.1.1) and `tests/test_engine.py` (v0.2.0) exist and need no Claude or n8n; CI is open | Partly done |
| 11 | P3 | Kit guide (`docs/kit.md`) regenerated from the Claude Doc on each release | Two copies can drift | Open |
| 12 | P1 | Test on ColePC what v0.1.1 did not: runner as a Task Scheduler job at logon, published schedules, heartbeat and error alerts firing, export/restore from a backup | Needs a real venture, the n8n owner login and an alert webhook | Open |
| 13 | P2 | Decide whether the secrets hook should act only inside venture repos | Installed for the whole user account, it blocks `.env` access for Claude in every project on the PC, not just ventures | Open, CEO's call |
| 14 | P2 | Support two ventures on one PC: per-venture runner and n8n ports, compose project name | v0.3.0: scaffold picks a free pair and records it in `config/runtime.yaml`; tested with two running side by side. Ventures from before v0.3.0 keep 8765/5678, so only one of those fits on a PC | Done (0.3.0) |
| 15 | P2 | n8n job ids are per minute, so two starts in the same minute share a job | `New job id` code node uses a timestamp cut to minutes | Open |
| 16 | P2 | `migrate` needs a Claude Docs → markdown step | Red Media's PRFAQ, OS and Gate 1 lived in Claude Docs; converter written ad hoc. Shipped `scripts/doc2md.py` in v0.2.0; migrate skill should call it | Partly done |
| 17 | P2 | Scaffold doesn't create `shared/`, `.claude/skills/`, or copy plugin agents into the venture | Red Media migration had to add them by hand | Open |
| 18 | P1 | Gate-after-downstream ordering: a gate that needs a later M stage's result (fact-sheet gate needs fact-verify) | Orchestrator only runs fact-verify after fact-sheet passes; the gate had to run the worker inline. Option: `pre_gate: [worker]` in stages.yaml | Open |
| 19 | P1 | Workers could not fail with findings; failed runs bounced forever; missing workers crashed the orchestrator; `hash_files` couldn't be job-specific | Fixed in v0.2.0: `Result` class, stale-failed re-run, NOT BUILT exit 6, `{job}` templating, `orchestrate.py`, `stage_hash.py` | Done |
| 20 | P2 | Runner had no per-stage tools (gates need Task, research needs WebFetch) | Fixed in v0.2.0: `tools:` in stages.yaml | Done |
| 21 | P2 | Subagents can't spawn gate subagents, so in interactive runs the COO had to run every gate | Works headless via `claude -p` + Task tool; document the interactive pattern | Open |
| 22 | P2 | Any change to a shared rules file (`hash_files`) marks every stage that hashes it stale | Adding shot rules to lint_rules.yaml re-ran script-lint. Split rule files per stage | Open |
| 23 | P2 | Legal/compliance approvals should bind to exact artefact hashes everywhere | Red Media does it for script sha and frame sha (assemble refuses unreviewed frames). Make it a kit pattern: `approves: {stage: [paths]}` checked by worker_lib | Open |
| 24 | P2 | Some gov sites refuse automated fetchers without a contact user agent (sec.gov) | Venture setup should ask for a research contact identity once, stored in config | Open |
| 25 | P3 | Pace/length rules must come from measured data, not guesses | Narrator measured 128 wpm vs 150 assumed; script ran 21 min | Open |
| 26 | P3 | Role subagents that find a bug in another role's code should file a proposal, but `docs/proposals/` isn't scaffolded | Visual Director couldn't file one | Open |
| 27 | P2 | `stage_input.py` and the runner's skip check ignored `hash_files` (key differed from the orchestrator's) | Fixed in v0.2.0 | Done |
| 28 | P1 | Fixing a worker didn't re-run its stage ("already done" on stale code) | Fixed in v0.2.0: the stage's worker script is part of its input key | Done |
| 29 | P1 | A re-fetch with identical content (new timestamps, raw-byte nonces) made every downstream judgment stage stale | Fixed in v0.2.0: `stable()` drops `*_at` and `volatile_*` keys before hashing; `scripts/rekey.py` re-keys judgment stages once after a hashing-scheme change (logged to ledger/rekey.log) | Done |
| 30 | P2 | n8n stops at a rejected stage instead of running the revision loop itself | Only `orchestrate.py` knows about `revise:`. Option: n8n calls one runner endpoint that drives the orchestrator | Open |
| 31 | P2 | A `blocked` stage stays blocked even after its input changes | `orchestrate.py` exits 5 before checking freshness; today someone must delete the stage's output.json. Safe default for a legal red, awkward for a missing input | Open |
| 32 | P2 | Ventures keep the script copies they were scaffolded with | A kit update does not reach `scripts/` in an existing venture repo; needs an `upgrade` mode in `scaffold.py` | Open |
| 33 | P3 | The hook also blocks shell commands that only mention the protected folder, such as a script typed inline | Hit twice while developing the kit on ColePC; nothing was being read. Use the Write tool for such files. Loosening the rule is the CEO's call | Open |
