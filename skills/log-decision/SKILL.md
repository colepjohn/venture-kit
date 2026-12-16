---
name: log-decision
description: Write a decision record (T12) for a non-obvious choice - context, options, decision with evidence, tools used and why, revisit trigger. Use whenever a choice could later need defending.
argument-hint: "<decision in a few words>"
---
# Log a decision

1. From the conversation and files, fill `docs/templates/T12-decision.md` into `docs/decisions/<YYYY-MM-DD>-<slug>.md`.
2. Level: L0 employee, L1 COO, L2 CEO. If it is L2 and the CEO has not decided, don't record it as decided: draft a CEO scorecard instead.
3. Evidence must be linkable (file path, URL, data). No evidence → say so and lower confidence.
4. One screen max. Commit with the message `decision: <title>`.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
