# {{VENTURE_NAME}} — read first
This repo is the company. Docs in docs/, roles in .claude/agents/, contracts in contracts/, pipeline in pipeline/.
Built with venture-kit v{{KIT_VERSION}}.

Before any task:
1. Read docs/handbook.md (tenets) and docs/what-works.md.
2. Write a plan (goal, steps, inputs, tools, success test) in runs/<job>/<stage>/plan.md, or in the task's proposal.
3. If the plan touches another role's work, run /venture-kit:design-review first (max 3 rounds).

While working:
- Mechanical steps: use or write a script in pipeline/workers/. Never do by hand what a script can do.
- Validate every output: python scripts/validate_contracts.py runs/<job>/<stage>/output.json
- Never read secrets/, never edit config/limits.yaml, never publish, spend or send without the gate.

When done:
- Write decision-log.md (what, options, evidence, why this tool).
- End with "What I'd improve": self / product / system.
- Changes to how we work: a proposal in docs/proposals/ and a CHANGELOG line.
