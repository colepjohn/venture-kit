---
name: scorecard
description: Build the weekly one-screen CEO scorecard - core KPIs and operating KPIs with 🟢🟡🔴 thresholds, pipeline health, cost per unit, improvements adopted, and decisions needed. Use weekly or whenever the CEO asks how things are going.
argument-hint: "[week date]"
---
# Weekly CEO scorecard

1. Pull data with scripts, not by reading pages: `ledger/costs.csv` (cost per unit, Claude cost estimates), `runs/*/*/status.json` (failures, retries, first-pass gate rate), retro and proposals for improvements adopted, and the venture's KPI source. If a KPI needs a new data pull, write a script for it under `scripts/` and reuse it next week.
2. Fill `docs/templates/T14-scorecard.md` into `docs/scorecards/<date>.md`. Thresholds come from the plan; mark ones that are still estimates.
3. Bottom line first, one sentence. Then the table. Then decisions needed with a recommendation each, or "none". Apply the portfolio rule.
4. Post only that screen to the CEO. Everything else stays in the repo.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
