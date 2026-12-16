---
name: hire
description: Add a specialist employee (agent role) to a venture - make the case, write the role card with rubric and gold examples, run design review, trial on 2 units, and record it. Use when a gate keeps failing, a bottleneck appears, or a new capability is needed.
argument-hint: "<role name> [why]"
---
# Hire a specialist

The COO has standing authority to hire; lean toward it when a specialist would raise quality, cut cost or remove a bottleneck. Hires needing spend above `config/limits.yaml` go to the CEO as a scorecard.

1. Case: name the gap with evidence (failing gate, KPI, recurring proposal, new capability). Write it as a proposal in `docs/proposals/`.
2. Role card: copy `.claude/agents/_role-card-template.md` to `.claude/agents/<role>.md`. One job. Minimal tools. Model tier: cheapest that should pass the gate. Rubric of 3-6 concrete criteria. Shared vs per-unit by the split rule (shared if the skill is unit-independent and improves by seeing all units).
3. Gold examples: put 2 reference outputs in `examples/<role>/` (from the best real work or carefully written by you and marked SYNTHETIC).
4. Gate: write `pipeline/gates/<stage>.md` (T11) if the role owns a stage.
5. Design review at Tier 3 with the roles it hands work to and from.
6. Trial: the role works 2 units with outputs reviewed before they count. Calibrate the rubric on 3 outputs.
7. Record: T12 decision, CHANGELOG line, org list in `docs/handbook.md` or `docs/org.md`. Mention it in the next weekly scorecard.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
