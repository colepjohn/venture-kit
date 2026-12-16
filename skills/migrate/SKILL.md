---
name: migrate
description: Move an existing venture, repo or Claude project onto the Venture Kit without breaking it - snapshot, audit, plan, then wrap/shadow/cut over one workflow at a time. Use when the CEO wants an existing business brought onto the kit.
argument-hint: "[existing folder or project] [target folder]"
---
# Migrate an existing venture

Read the Migration Guide in `${CLAUDE_PLUGIN_ROOT}/docs/kit.md` first. Never rewrite everything at once. Anything that spends money, publishes, messages customers or trades moves last.

## M0 Snapshot (automated)
1. Plan in chat (6 lines): sources, target, live systems, rollback point.
2. Scaffold the target with `scripts/scaffold.py --target <folder> --answers answers.json --git` (build answers from what exists; ask the CEO only for gaps).
3. Copy existing instructions, docs, prompts, scripts and notes into `archive/<date>/` read-only (convert Claude Docs exports to markdown with `python ${CLAUDE_PLUGIN_ROOT}/scripts/doc2md.py`). List credentials by name and location only, never values. Commit.
4. Write `docs/live-systems.md`: everything live, what it touches, how to stop it.

## M1 Audit (automated)
Fill `docs/migration-audit.md` with the 12-row audit table from the guide (kit element, exists today, gap, 🟢🟡🔴, action), plus per workflow: frequency, cost, failure rate, who runs it.

## M2 Plan (CEO approves)
Write `docs/prfaq.md` for the post-migration venture and `docs/plan.md` as a migration plan: one phase per workflow, lowest risk first, each with its rollback. Send a one-screen scorecard naming what could break. Wait for approval.

## M3 Knowledge (automated)
Rewrite project instructions and memory from `setup/`; turn prompts into role cards; write the handbook and bible. A fresh session must be able to explain the venture from the repo alone.

## M4 Per workflow, in order: wrap → shadow → cut over
1. Wrap the existing step behind a contract (`/venture-kit:add-stage`) without changing logic.
2. Build the new version; run both on the same inputs for 3 runs (1 week if live). Compare quality, cost, failures in a table.
3. Cut over only if new ≥ old; log a T12 decision. Keep the old path runnable behind a flag for 2 weeks, then archive.
4. One workflow in shadow at a time. Live systems: paper/sandbox first, CEO gate to go live, limits in `config/limits.yaml`, kill switch tested.

## M5 Loop on
Start `/venture-kit:scorecard` weekly and `/venture-kit:retro` from the first cut-over. Close with a migration retro and file kit feedback.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
