---
name: onboard
description: Set up a brand-new venture on the Venture Kit (company OS + deterministic engine). Interviews the CEO, scaffolds the repo, drafts PRFAQ, plan, handbook and org, checks infra, and stops at Gate 0. Use when the CEO starts a new business or project.
argument-hint: "[venture name] [target folder]"
---
# Onboard a new venture

Goal: take the CEO from idea to an approved-ready PRFAQ + plan and a working repo, with the CEO spending about 45 minutes total. You do everything a machine can do; the CEO only answers questions, installs software, types keys into files, and approves Gate 0.

Plugin root: `${CLAUDE_PLUGIN_ROOT}`. Kit guide: `${CLAUDE_PLUGIN_ROOT}/docs/kit.md` (read the Core model and Setup Guide sections first).

## 0. Plan first
Write a short plan in chat (steps below, target folder, what you need from the CEO) before acting. Keep it to 6 lines.

## 1. Interview (one message, numbered, defaults offered)
Ask these 10 at once; accept "default" for any:
1. Venture name and one-sentence goal (what, for whom, target by when)
2. Business model and first revenue path
3. Hard limits: what must never happen (legal, money, platform)? Suggest domain defaults.
4. Monthly budget cap, COO per-tool limit, one-off limit (default $100 / $25 / $50)
5. Machine for device work (default ColePC) and target folder (default `C:\Users\colep\source\repos\<slug>-os`)
6. Timezone (default America/New_York)
7. Units of work (e.g. video, client site, strategy) and whether there will be several units (channels, clients)
8. Known competitors or reference examples
9. Time to first output the CEO wants
10. Anything the CEO wants to review personally at first
Do not ask anything you can research yourself.

## 2. Scaffold (automated)
1. Write the answers to `answers.json` (uppercase keys from `scripts/scaffold.py --help`; HARD_LIMITS and VENTURE_TENETS as short prose).
2. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py" --target "<folder>" --answers answers.json --git`.
3. Read its JSON result. Fill every placeholder left in `docs/` and `setup/` from the answers and your research. Leave nothing as `{{...}}` except numbers you truly can't know yet, marked "TBD in Phase 1".

## 3. Draft the documents (automated, defensible)
- `docs/prfaq.md` (T3) with a risk deep dive if there is any legal, money or policy exposure. Use web research; cite links; mark estimates "unverified".
- `docs/plan.md` (T4) with dates from today, gates, money rules, and the CEO decisions list.
- `docs/handbook.md` (T7): venture tenets above the kit tenets.
- Draft org: list jobs → roles (one job each), mark shared vs per-unit, always include quality-gatekeeper and risk-reviewer. Create role cards with `/venture-kit:hire` logic but mark them DRAFT; don't run trials yet.
- `pipeline/stages.yaml`: replace the example stages with the real stage list, each marked J or M. Push everything possible to M.
- Log each non-obvious choice with a T12 record in `docs/decisions/`.

## 4. Infra (mostly automated)
Run the `setup-infra` skill's checks: `python scripts/check_infra.py`. Fix every 🔴 you can. List the CEO-only steps (install Docker Desktop, type keys into `secrets/.env`, n8n owner login) as a short checklist. n8n is not needed until Phase 3; don't block Gate 0 on it.

## 5. Claude project handoff
`setup/claude-project-instructions.md` and `setup/memory-index.md` are ready to paste into the venture's Claude project. If you are running inside that project and can write its memory, save the memory index yourself; the CEO pastes the instructions.

## 6. Gate 0 scorecard (the only thing the CEO reads)
Post one screen: bottom line, a 🟢🟡🔴 table (market, risk, tooling, timeline, cost, infra), the CEO decisions with recommendations, and the CEO-only checklist. Ask for Gate 0 approval. Commit everything with a clear message. Do not build pipeline code before Gate 0.

## Close out (every run)
1. End your reply with "What I'd improve": one line each for self (this skill), product (what you produced), system (the kit or process).
2. Append that as one row to `docs/kit-feedback.md` in the venture repo: `| <date> | <skill> | <.venture-kit-version> | <self / product / system> |`. Create the file from the kit template if missing.
3. If the same problem appears in 2+ rows, suggest running `/venture-kit:improve-kit`.
