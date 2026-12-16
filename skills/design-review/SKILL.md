---
name: design-review
description: Run a tiered design review on a proposal - pick reviewers by impact, collect approve/changes/block with reasons and fixes, iterate up to 3 rounds, escalate, and log the outcome. Use before any work that touches another role, or any Tier 2-4 plan.
argument-hint: "<proposal file or description> [tier 1-4]"
---
# Design review

Tiers (handbook): 1 technical (peers) · 2 unit plan (leads + risk-reviewer) · 3 operations (COO + peers) · 4 strategy (CEO, scorecard only).

1. Make sure the proposal exists as a file in `docs/proposals/` using the design format: goal and success test, approach, alternatives considered, risks, reviewers requested. Write it if missing.
2. Pick 1-3 reviewers whose work it touches from `.claude/agents/`. Always add `risk-reviewer` if it names a real person or company, spends money, publishes, or touches live systems.
3. Round: run each reviewer as a subagent with only the proposal and its own role card. Each returns `approve | approve with changes | block`, a reason and a suggested fix. Append a review log to the proposal.
4. The author revises and answers every comment. Repeat. After 3 rounds without approval, escalate one tier: Tier 1-2 → COO decides; Tier 3 → COO decides with a T12 record; Tier 4 → CEO scorecard.
5. When approved: mark the proposal APPROVED, write a T12 record, and note whether this plan type can be reused without review next time.
Keep each review short and specific. Design review checks plans; the quality-gatekeeper checks outputs.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
