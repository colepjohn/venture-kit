---
name: retro
description: Run a blameless postmortem (day 7, day 28 or incident) or the weekly retro - pull metrics and gate data, find root causes, update What Works, and triage improvement proposals. Use on schedule or after any failure.
argument-hint: "<postmortem <unit> <day7|day28|incident> | weekly>"
---
# Postmortem or weekly retro

## Postmortem
1. Gather: the unit's `runs/<job>/` outputs, gate scores, `ledger/costs.csv` rows, KPIs from the analytics source the venture uses.
2. Fill T13 into `docs/postmortems/<date>-<unit>-<day>.md`: scorecard, what worked, what didn't, blameless root cause, "What I'd improve" (self / product / system).
3. File a T15 proposal for each fix worth testing.

## Weekly retro
1. Read this week's postmortems, decisions, proposals, gate pass rates, costs, `docs/kit-feedback.md`.
2. Fill T13-retro into `docs/retros/<date>.md`: keep / stop / try, proposals adopted / testing / declined with reasons (COO decides L1 here), What Works changes.
3. What Works: add a rule only with 2+ units or 1 incident of evidence; retire rules that stopped holding; keep it under 2 pages.
4. Bump the venture OS version in CHANGELOG for adopted changes. If kit-level problems recur, run `/venture-kit:improve-kit`.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
