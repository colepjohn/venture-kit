# venture-kit

A Claude Code plugin that sets up a new venture, or migrates an existing one, onto a portable operating system:
a company layer (tenets, roles, design review, gates, learning loop, KPI scorecards) on top of a deterministic
engine (git repo, Python workers, a local runner, self-hosted n8n), with Claude used only at judgment steps.

Full guide: the "Venture Setup & Migration Kit" doc (v0.1), mirrored in `docs/kit.md`.

## Install (once per machine)

```
/plugin marketplace add <path-or-github-url-of-this-repo>
/plugin install venture-kit@venture-kit
```

For local testing without installing: `claude --plugin-dir ./venture-kit`.

## Use

| Command | When |
| --- | --- |
| `/venture-kit:onboard` | Start a brand-new venture. Interviews you, then builds everything up to Gate 0. |
| `/venture-kit:migrate` | Move an existing venture or Claude project onto the kit, one workflow at a time. |
| `/venture-kit:setup-infra` | Install and check the runtime: repo, secrets, runner, n8n, backups, alerts. |
| `/venture-kit:prfaq-plan` | Draft or revise the PRFAQ and phased plan. |
| `/venture-kit:design-review` | Run a tiered design review on a proposal. |
| `/venture-kit:hire` | Add a specialist role (role card, rubric, gold examples, trial). |
| `/venture-kit:add-stage` | Add a pipeline stage (contract, worker or prompt, gate, n8n node). |
| `/venture-kit:run-stage` | Run one judgment stage for one job (called by the runner / n8n). |
| `/venture-kit:log-decision` | Write a decision record. |
| `/venture-kit:retro` | Postmortem (day 7 / 28 / incident) or weekly retro. |
| `/venture-kit:scorecard` | Weekly CEO scorecard. |
| `/venture-kit:improve-kit` | Propose a change to this kit from any venture. |

## What the CEO still does

Create accounts, install Docker Desktop, type API keys into `secrets/.env` (never into chat), create the n8n
owner login, and approve gates. Everything else is automated.

## Layout

```
.claude-plugin/   plugin.json, marketplace.json
skills/           12 skills
agents/           quality-gatekeeper, risk-reviewer
hooks/            secrets guard + gate guard
templates/        files copied into a venture repo (T1-T15, compose, stages, settings)
scripts/          scaffold, validate_contracts, runner, gen_n8n_workflow, check_infra, guard
docs/kit.md       the guide
```

Scripts need Python 3.12+ with `pyyaml` and `jsonschema`.
