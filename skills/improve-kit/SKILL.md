---
name: improve-kit
description: Turn recurring feedback from any venture into evidenced improvement proposals for the Venture Kit itself (skills, templates, scripts, guide), and maintain the kit's backlog and changelog. Use when kit-feedback shows a repeat problem, after a retro, or when asked to make the kit better.
argument-hint: "[venture repo path(s)]"
---
# Improve the kit

The kit is a product that always improves. Nothing in it is set in stone.

1. Read `docs/kit-feedback.md` (and recent retros) in each venture repo given, plus `${CLAUDE_PLUGIN_ROOT}/BACKLOG.md` and `CHANGELOG.md`.
2. Cluster the feedback. A problem seen in 2+ runs, or 1 failure, becomes a proposal (T15 with `Target: kit`): problem with evidence, exact change, expected effect, test, risk.
3. Add each to `BACKLOG.md` in the kit repo with a priority (P1 breaks setup or safety, P2 costs CEO time, P3 polish). Don't duplicate existing items; add evidence to them instead.
4. Changes to the 10 kit tenets need the CEO. Everything else: the Red project COO decides. When a change is made, bump `version` in `.claude-plugin/plugin.json` (patch for fixes, minor for new skills/templates), add a CHANGELOG row (what, why, evidence, who proposed), and validate with `claude plugin validate`.
5. Report a short scorecard: proposals filed, adopted, version now.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
