---
name: prfaq-plan
description: Draft or revise a venture's PRFAQ (with risk deep dive) and phased plan with gates, from research files and web research, ending in a CEO scorecard. Use at onboarding, before a gate, or when direction changes.
argument-hint: "[draft | revise <what changed>]"
---
# PRFAQ and phased plan

1. Plan (≤6 lines): what changed, which sources, what the CEO must decide.
2. Read `docs/prfaq.md`, `docs/plan.md`, `docs/what-works.md`, recent `docs/decisions/` and research outputs in `runs/` or `docs/research/`.
3. Research anything time-sensitive on the web; cite every number; mark estimates "unverified".
4. PRFAQ (T3): CEO summary table first, press release dated 6 months out, customer + internal FAQ, metrics with targets, risks with mitigations, risk deep dive ending in concrete rules.
5. Plan (T4): phases with goal, deliverables, exit criteria and a CEO gate each; money rules; CEO decisions with a recommendation each.
6. Get design review from risk-reviewer (and any role whose work changes) via `/venture-kit:design-review` at Tier 4.
7. Commit, log a T12 record, and post a one-screen scorecard: bottom line, 🟢🟡🔴 table, decisions. Status in plan.md stays DRAFT until the CEO approves; then mark APPROVED with the date.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
