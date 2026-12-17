# Venture Setup & Migration Kit (v0)

Dec 16, 2026 · @Cole Johnston

## Summary

Any venture, new or existing, can run on the same operating system: a company layer (roles, reviews, gates, learning loop) on top of a deterministic engine (a git repo, scripts and a scheduler, with LLMs only at judgment steps). This kit is how to set one up in about 2 days, or move an existing one over in 1 to 3 weeks without breaking it.

| Part | What it gives you | Time | Status |
| --- | --- | --- | --- |
| Core model | The 3 layers, 10 rules, and the portable culture: improvement loop, design review, hiring and spend rules | 10 min read | 🟢 Drawn from the approved Red Media OS |
| Setup Guide | 9 steps from idea to an approved Phase 1 plan and a working repo | 1–2 days | 🟡 v0, not yet run on a second venture |
| Migration Guide | Audit, map, then move one workflow at a time, never a big-bang rewrite | 1–3 weeks | 🟡 v0, untested |
| Templates | 15 copy-paste files with `{{PLACEHOLDERS}}` | Copy as needed | 🟢 Ready |
| Appendix | YouTube channel 1 as a worked example; rules for high-risk domains such as trading | Reference | 🟢 |

New in v0.1: **Infrastructure setup** (repo, secrets, headless Claude, n8n 3.x in Docker behind a local runner, backups, monitoring) and a **plugin proposal** that turns the kit into one `/venture-kit:onboard` command, awaiting CEO approval.

How to use it:

1. New venture: read the Core model, then follow the Setup Guide top to bottom.
2. Existing venture: read the Core model, then run the Migration Guide. It points into the Setup Guide for each piece.
3. Copy templates from the Templates section. Replace every `{{PLACEHOLDER}}`; delete any section that does not apply and log why.

This is v0. Channel 1 of Red Media is the first full run of the system. Anything it proves wrong gets changed here, with a line in the Changelog. Every venture that uses the kit should file improvements back to it.

## Core model

Every venture is a company of specialist AI employees, run like a software project, on an engine where code does the work and LLMs make the calls. Cole is CEO and sees only top-level direction; a COO (the project's coordinating Claude) runs everything else.

### The three layers

| Layer | What lives here | Built with | Rule |
| --- | --- | --- | --- |
| Company | Tenets, role cards, design review, gates, decision log, retros, KPI scorecard | Markdown in the repo, Claude project instructions and memory | Decides what to do and whether output is good enough |
| Judgment | Steps that need taste or reasoning: research, writing, scoring, classifying, reviewing | Claude Code subagents and skills (one per role), `claude -p` for headless runs | Reads a JSON or markdown contract in, writes one out; never moves files or calls side-effect APIs |
| Mechanics | Everything repeatable: data pulls, transforms, renders, uploads, schedules, retries | Python or Node scripts in the repo; cron, then self-hosted n8n | Idempotent, deterministic, logged; no LLM in the loop |

### The 10 rules

These come from the Red Media OS and apply to every venture. Higher rules win when two conflict.

1. **Truth and safety first.** No unsourced claims, no unreviewed risk. Each venture names its own hard limits (legal, financial, platform policy).
2. **Quality beats volume.** Gates set the bar; speed comes from automation, never from skipping a gate.
3. **Plan before acting.** Every task starts with a written plan: goal, steps, inputs, tools, success test.
4. **Every action is defensible.** Every output ships with a decision log: what, options, evidence, why this tool. No log, no handoff.
5. **Design review before work.** Plan, propose, peer review, iterate (3 rounds max, then escalate one tier), act. Plans roll up: task, project, operations, strategy. The CEO sees only strategy.
6. **One job per employee.** Each role reads only the files it needs and hands off one fixed document.
7. **Automate the repeatable.** Before any recurring task, ask whether code could do it more cheaply. Weigh how long the code lasts and how widely it is reused.
8. **The repo is the source of truth.** Prompts, configs, contracts, state and decisions live in git. Chat is for talk, not storage.
9. **Always improving.** Every deliverable ends with "What I'd improve" (self, product, system). Anyone can propose a change to anything, including this kit.
10. **CEO time is scarcest.** Everything sent to the CEO is a one-screen scorecard: 🟢🟡🔴 signals, bottom line, recommendation.

### Decision levels

| Level | Who decides | Typical decisions | How the CEO hears |
| --- | --- | --- | --- |
| L0 Employee | The role doing the work | Wording, sources, parameters | Not at all unless a gate fails |
| L1 COO | Project coordinator | Priorities, schedule, model tiers, rubrics, hires, spend inside limits | Weekly scorecard |
| L2 CEO | Cole | Spend over limits, launches and kills, pivots, new accounts, tenet changes | Scorecard with a recommendation |
| Stop the line | Anyone | Legal, policy, safety or money-loss risk | Work halts; CEO told same day if still red |

### What is shared and what is per venture

Each venture keeps its own Claude project, repo and memory. What travels between them is this kit and the `/shared` library (LLM wrapper, logging, notifications, contract validation, queue utilities). A venture copies the kit; it never reads another venture's files.

## Culture and operating rules (portable)

These are the values and working rules every venture inherits unchanged. They expand the 10 rules above into how work actually runs. A venture may add rules on top; it may not drop one without a CEO decision.

### Universal vs venture-specific

| Universal (copy as is) | Venture-specific (fill per venture) |
| --- | --- |
| The 10 rules, culture of improvement, design review, decision levels, stop the line | Hard limits and what triggers stop the line (e.g. defamation for media, max loss for trading) |
| Plan, decision log, "What I'd improve" on every deliverable | Which roles exist, and which are shared or per unit |
| Separate maker and judge; gates at 8/10 with no item under 6 | Rubric criteria per gate, and the unit bible (style, audience) |
| Scorecards with 🟢🟡🔴 and a bottom line; CEO sees only strategy | The KPIs and their thresholds |
| COO authority to hire specialists; spend limits exist | The dollar amounts of the cap and limits |
| Repo as truth, J/M split, contracts, idempotent workers | Stage list, tools and platforms |

### Culture: always improving, nothing set in stone

Every employee strives to be the best at its job and is expected to make itself, its work and the company better. Saying "this could be better" is part of the job, not criticism. Nothing is fixed, including this kit.

1. **Every deliverable ends with "What I'd improve":** one line for myself (role card, prompt, skills), one for the product, one for the system (handoff, rubric, tool, rule). "Nothing" needs a reason.
2. **Anyone can propose a change to anything,** including tenets and this kit, using T15.
3. **Proposals are small and evidenced:** problem, change, evidence, how we'll know it worked.
4. **The COO decides weekly:** adopt, test or decline, with the reason logged. L2 items go to the CEO as a scorecard.
5. **Test before adopting** when possible: run the change on the next units and keep it only if gate scores or KPIs hold or improve.
6. **Declined is not dead:** it stays on file and can return with new evidence.
7. **The OS is versioned:** every adopted change bumps the version and adds a changelog line (what, why, who, evidence), so when results move we can see what changed.

### Quality first, ship fast inside the gates

- Quality is paramount; the gates set the bar. Speed comes from automation and reuse, never from skipping a gate. A good unit this week beats a perfect one next month.
- **No one grades their own work.** A separate Quality Gatekeeper scores every handoff and never edits it.
- **No plan or decision log, no handoff,** however good the output looks.
- **Stop the line:** any employee can halt work on a legal, policy, safety or money-loss risk. The COO reviews within 24 hours.

### Plan first, every action defensible

- Every task starts with a written plan: goal, steps, inputs, tools, success test.
- Every output carries a decision log: what was decided, options considered, evidence (sources, data, tests) and why this tool or approach. Anyone should be able to audit and defend any choice later.

### Tiered design review

No work starts until the peers it affects approve its plan. Plans are cheap to change; finished work is not.

| Tier | Who proposes | Who approves | Covers |
| --- | --- | --- | --- |
| 1 Technical design | Each employee | Peer reviewers whose work it touches | How one step is done |
| 2 Project or unit plan | Unit lead | Department leads + Risk/Legal Reviewer | The whole unit of work |
| 3 Operations | COO | COO with peer review | Process, tools, budget within limits, schedule, hires |
| 4 Strategy | COO | CEO | Direction, launches and kills, budget increases |

- Reviewers are chosen by impact, usually 1 to 3. Each answers approve, approve with changes, or block, with a reason and a fix.
- After 3 rounds without approval, the next tier decides and logs a decision record.
- Once a plan type is approved, it is reused without review until something about it changes.
- Design review checks plans; the Gatekeeper checks outputs. Both are required.

### Run like a company: CEO, COO, employees

- **CEO time is the scarcest resource.** The CEO sees only Tier 4, always as a one-screen scorecard: 🟢🟡🔴 signals, bottom line, options with a recommendation, deadline, and whether it's reversible. Work continues on the recommended option where it can be undone.
- **The COO has standing authority to hire** specialists or whole departments whenever one would raise quality, cut cost or remove a bottleneck, and should lean toward it. Process: case with evidence, role card with rubric and 2 gold examples, design review, trial on 2 units, decision record and changelog. Hires needing spend above limits go to the CEO.
- **Spend like owners.** A fixed monthly cap covers tools, tokens and assets until results justify more. The COO approves within per-tool and one-off limits; anything that would breach the cap goes to the CEO. Use the cheapest model and tool that pass the gate, and track cost per unit.
- **One job per employee; build once, clone many.** Anything done twice becomes a template, skill, script or agent. Anything specific to one unit lives in its bible, never in a shared file, so improving a shared role card improves every unit at once.
- **Learn in writing.** Decision log on every task, postmortem on every unit and incident (blameless), weekly retro, and a What Works playbook under 2 pages. A lesson becomes a rule only after 2 or more units, or 1 incident, show it.

### Built-in AI practices for quality and token efficiency

| Practice | Why |
| --- | --- |
| One narrow agent per job, with only the tools it needs | Less context, fewer mistakes, cheaper runs |
| Separate generator and judge | Iterating against clear criteria improves output |
| Lead agent orchestrates variable work per unit | Work per unit varies; a lead assigns subtasks |
| Fixed handoff documents instead of full history | Each agent reads a few short files, not the whole conversation |
| Stable content first in every prompt (role card, bible, What Works) | Reused prefixes are cached and cost less |
| Model tier per role, tuned by gate pass rate | Strongest model only where judgment drives quality |
| Scripts for anything mechanical | Code costs tokens once to write and nothing per run |

## Setup Guide: new venture

Nine steps take a new venture from idea to an approved plan, a working repo and a staffed org. Steps 1–3 are documents only; nothing gets built until the CEO approves the plan at step 3. Each step names its output, its template (T1–T14 below) and who signs off.

**Before you start (once per machine):** Claude Max plan; Claude Code on the main workstation (ColePC); git, Python 3.12+ and Node 20+; a GitHub account for private repos. Optional later: Docker for self-hosted n8n.

### Step 1. Open the project (30 min)

1. Create a new Claude project named for the venture.
2. Paste **T1 Project instructions** into the project's instructions and fill the placeholders: venture goal, CEO, budget, hard limits, machine.
3. Seed memory with **T2 Memory index**: one line per subject, with details in their own files (`company-os.md`, `phase1-research.md` and so on).
4. Done when: a fresh thread in the project can state the goal, the budget, the hard limits and "plan before acting" without being told.

### Step 2. Write the PRFAQ (2–3 hours)

1. Fill **T3 PRFAQ**: a press release dated 6 months out, customer and internal FAQs, success metrics with targets, top risks, and a cost estimate marked "unverified".
2. Add a **risk deep dive** if the domain has legal, financial or platform-policy exposure (most do). End it with concrete rules, not advice.
3. Done when: the CEO can read the summary scorecard in 1 minute and knows what success looks like.

### Step 3. Write the phased plan and get approval (1 hour)

1. Fill **T4 Phased plan**: Research, Implementation, Testing and launch, Scale and autopilot. Each phase has a goal, deliverables, exit criteria and a CEO gate.
2. Set the money rules: monthly cap, trial budget, COO per-tool limit.
3. List the CEO's decisions with a recommendation each.
4. **Gate 0:** the CEO approves the PRFAQ and plan. Log it in memory and the decision log. Nothing below starts until then.

### Step 4. Create the repo (1 hour)

1. Create a private GitHub repo (`{{venture}}-os`) and clone it on the workstation.
2. Lay out **T5 Repo skeleton**. Commit the PRFAQ, plan and handbook as markdown under `docs/`.
3. Add **T6 CLAUDE.md** at the root so every Claude Code session loads the rules.
4. Copy `/shared` from the template library rather than writing it fresh.
5. Done when: `git log` shows the approved plan as the first commit and CI (or a pre-commit hook) validates contracts.

### Step 5. Write the handbook (1 hour)

1. Fill **T7 Handbook**: mission, tenets (keep the 10 rules; add venture-specific ones above them), decision levels, spend limits, stop-the-line triggers, culture.
2. Done when: the CEO approves tenets and decision rights (an L2 decision).

### Step 6. Design the org (2–3 hours)

1. List every job the venture does, from the plan. Group into roles: one job each.
2. Split shared from per-unit roles. A role is **shared** when its skill doesn't depend on the unit (a channel, client, strategy) and improves by seeing all of them, such as fact-checking, compliance, analytics and quality scoring. It sits **per unit** when its output must match that unit's style.
3. Always include: a Quality Gatekeeper (scores, never edits) and a Risk or Legal Reviewer with veto if step 2 found real exposure.
4. Write each role on **T8 Role card**. Save it as `.claude/agents/<role>.md`. Add 2 gold-standard examples per role in `examples/`.
5. Write a **unit bible** (style, audience, rules) for each unit. Role cards stay identical across units; only the bible changes.
6. Done when: every pipeline stage in step 7 has exactly one owning role.

### Step 7. Design the pipeline (half a day)

1. Draw the stages from input to output to monitoring. Mark each stage **J** (judgment, LLM) or **M** (mechanical, code). Push every step you can to M.
2. For each handoff, write a contract with **T9 Contract**: a JSON Schema in `contracts/`. Each job writes to its own folder `runs/<job_id>/<stage>/` with `output.json`, `decision-log.md` and `status.json`.
3. Build mechanical workers from **T10 Worker**: idempotent (rerun is safe), validate input and output against the contract, retry with backoff, log JSON lines.
4. Define gates with **T11 Gate rubric**: pass is an average of 8/10 with no item below 6. A gate rejects any output without a plan and decision log.
5. Phase 2: run stages by hand or with a simple `make`/script runner. Phase 3: once the pipeline has run end to end twice, wire it into n8n (cron, webhooks, retries) calling scripts and `claude -p`.
6. Done when: one item runs end to end with every gate scored and cost and time logged per stage.

### Step 8. Turn on the learning loop (30 min)

1. Add **T12 Decision record**, **T13 Postmortem and weekly retro**, a `what-works.md` playbook (under 2 pages, evidence per rule) and `CHANGELOG.md`.
2. Add **T15 Improvement proposal**. The COO reviews proposals weekly.

### Step 9. Set the KPI scorecard (1 hour)

1. Fill **T14 KPI scorecard**: 4–6 core outcome KPIs, 3–5 operating KPIs (cost per unit, CEO minutes per unit, first-pass gate rate, incidents, proposals adopted). Thresholds are guesses; reset them after the first 8 units of real data.
2. Write the portfolio rules: double down, fix and shut-down criteria.
3. Done when: the first weekly scorecard to the CEO fits on one screen.

### Setup checklist

- [ ] Project created, instructions and memory seeded (T1, T2)
- [ ] PRFAQ with risk deep dive (T3)
- [ ] Phased plan with gates, budget and decisions (T4); Gate 0 approved
- [ ] Private repo with skeleton and CLAUDE.md (T5, T6)
- [ ] Handbook with tenets and decision rights approved (T7)
- [ ] Role cards as agent files, gold examples, unit bible (T8)
- [ ] Pipeline stages marked J or M; contracts, workers, gates (T9–T11)
- [ ] Decision log, postmortem, retro, What Works, changelog, proposals (T12, T13, T15)
- [ ] KPI scorecard and portfolio rules (T14)

## Infrastructure setup (Windows workstation)

One Windows machine runs everything: git repo, Claude Code on the Max subscription, Python workers, and self-hosted n8n in Docker. n8n never runs Claude or scripts directly; it calls a small local **runner** that executes only allow-listed pipeline stages. That keeps n8n on its current major version (3.x, Docker only), keeps the subscription login on the host, and stops a workflow from running arbitrary commands.

### The stack

| Piece | Runs where | Job | Persistence |
| --- | --- | --- | --- |
| Git repo (`{{venture}}-os`) | Host, pushed to private GitHub | Source of truth for prompts, contracts, workers, workflows | Nightly push |
| Claude Code (`claude`) | Host, signed in with the Max plan | Judgment stages via `claude -p` | Per user login |
| Workers (Python) | Host, repo `.venv` | Mechanical stages | Called by runner |
| Runner (`shared/runner.py`) | Host, `127.0.0.1`, port from `config/runtime.yaml` | HTTP endpoint that runs one allow-listed stage for one job | Windows Task Scheduler, at logon |
| n8n 3.x | Docker Desktop (WSL2), `localhost`, port from `config/runtime.yaml` | Schedules, webhooks, retries, alerts, CEO approval pings | Compose `restart: unless-stopped`, Docker starts at login |
| Cloud scheduled tasks | Anthropic cloud | Judgment jobs that don't need local files; can be fired by n8n via API | Always on |

### Which scheduler for what

| Need | Use | Why |
| --- | --- | --- |
| Multi-step pipeline with retries and gates | n8n → runner | Deterministic, visual, retries built in |
| A recurring Claude job on local files (weekly retro, scorecard) | Claude Desktop local scheduled task | Simple; needs app open and machine awake |
| A Claude job that must run with the PC off | Cloud scheduled task | Runs on a fresh repo clone; 1-hour minimum interval |
| Quick polling while you work | `/loop` | Session-scoped |

### Step-by-step

**1. Machine prep (CEO, 20 min, once).** Install Git, Python 3.12+, Node 20+ and Docker Desktop (WSL2 backend). In Docker Desktop settings turn on "Start when you sign in". In Windows power settings set sleep to Never when plugged in. Install Claude Code and sign in with the Max account.

**2. Repo (automated).** Create the private repo from T5, add `.gitignore` entries for `secrets/`, `.env`, `runs/`, `.venv/`, and commit. Create `.venv` and install `requirements.txt`.

**3. Secrets (CEO pastes keys, rest automated).**

- All keys live in `secrets/.env` (gitignored). Workers load it; nothing else reads it.
- Block Claude from reading it in `.claude/settings.json`: `"permissions": {"deny": ["Read(./secrets/**)", "Read(./.env)", "Bash(cat *secrets*)"]}`.
- n8n keeps its own credentials, encrypted with `N8N_ENCRYPTION_KEY`. Generate it once, store it in `orchestration/.env` (gitignored) and in a password manager. Losing it makes saved n8n credentials unreadable.
- Rule: keys are typed into files or n8n by the CEO, never pasted into chat.

**4. Claude headless (automated).** Every judgment stage runs one command with fixed flags, through the runner:

```text
claude -p "/venture-kit:run-stage {{stage}} {{job_id}}" --model {{from stages.yaml or the role card}} \
  --output-format json --permission-mode acceptEdits \
  --allowedTools "Read,Write,Edit,Glob,Grep,Bash(python scripts/*),Bash(python pipeline/workers/*)" \
  --permission-prompts none --max-turns 40 --strict-mcp-config
```

- Don't use `--bare` for these runs: bare mode ignores the subscription login and needs an API key.
- The stage writes `runs/<job>/<stage>/output.json`. The runner validates it, rejects a pass that lacks a plan, decision log or gate score of 8+, and logs the `total_cost_usd` estimate to `ledger/costs.csv`.
- Keep runs short and single-purpose; Max plan limits assume ordinary individual use.

**5. Runner (automated).** `shared/runner.py` (about 80 lines, FastAPI or `http.server`): `POST /run {job_id, stage}` with a bearer token from `secrets/.env`. It looks up the stage in `pipeline/stages.yaml` and runs only that stage's worker or `claude -p` command, then returns the contract. It refuses any stage not in the file. Register it with Task Scheduler: trigger "At log on", action `.venv\Scripts\python.exe shared\runner.py`, "Restart on failure" 3 times.

**6. n8n (automated except first login).** `orchestration/docker-compose.yml`:

```text
services:
  n8n:
    image: docker.n8n.io/n8nio/n8n:3.6.4      # exact version; there is no bare "3" tag
    restart: unless-stopped
    ports: ["127.0.0.1:5678:5678"]            # local only
    env_file: .env                            # N8N_ENCRYPTION_KEY, GENERIC_TIMEZONE, TZ
    environment:
      - N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true
    volumes:
      - n8n_data:/home/node/.n8n
volumes:
  n8n_data:
```

Then `docker compose up -d`, open `http://localhost:<n8n_port>` (in `config/runtime.yaml`; every venture on a PC gets its own) and create the owner account (CEO, 2 min). SQLite is fine for one venture; move to the Postgres compose file only if executions pile up. The Execute Command node is disabled by default in n8n 2.x+ and should stay off: workflows call the runner with the HTTP Request node at `http://host.docker.internal:<runner_port>/run`.

**7. Wire the pipeline (automated).** One n8n workflow per pipeline, generated from `pipeline/stages.yaml`: Schedule or Webhook trigger → for each stage, HTTP Request to the runner (retry 3 times, 5 s apart (n8n's maximum)) → IF on `status` → on `needs_review`, send the CEO an approval message with a resume link (Wait node) → next stage. A separate Error Trigger workflow sends every failure to the CEO's alert channel. Workflow JSON is committed to `orchestration/workflows/` and imported, with the runner credential, by `python scripts/n8n_sync.py import`.

**8. Backups and recovery (automated).** Nightly Task Scheduler job on the host: `python scripts/n8n_sync.py export`, then commit and push the repo (n8n's Execute Command node is off, so n8n cannot run its own export). Weekly: copy the `n8n_data` volume to a dated archive. Recovery is clone repo, restore `orchestration/.env` key, `docker compose up -d`, import workflows.

**9. Monitoring (automated).** Heartbeat workflow pings the runner every 15 min and alerts on 2 misses. The weekly scorecard (T14) includes pipeline health: runs, failures, retries, cost per unit.

### When to add each piece

1. Phase 2: repo, secrets, workers, `claude -p` by hand or a `make`-style script. No n8n yet.
2. Phase 3, after 2 clean manual end-to-end runs: runner + n8n + alerts + backups.
3. Phase 4: move recurring Claude jobs to scheduled tasks, drop per-unit CEO review once gates hold.

Sources: [n8n Docker install](https://docs.n8n.io/deploy/host-n8n/install-options/install-with-docker.md), [n8n npm install](https://docs.n8n.io/deploy/host-n8n/install-options/install-with-npm.md) (npm stops at 2.x), [Execute Command disabled via NODES\_EXCLUDE](https://community.n8n.io/t/cant-enable-execute-command-node/268110), [Claude Code headless](https://code.claude.com/docs/en/headless.md), [Desktop scheduled tasks](https://code.claude.com/docs/en/desktop-scheduled-tasks.md), [cloud scheduled tasks](https://code.claude.com/docs/en/routines.md).

## Proposal: the Venture Kit plugin

Bottom line: package this kit as one Claude Code plugin, `venture-kit`, so that a single `/venture-kit:onboard` command sets up a new venture and the CEO only does what a machine can't (accounts, keys, approvals). About 1.5 days to build v0.1 and test it on a dummy venture. No spend. Awaiting CEO approval; nothing is built yet.

| Factor | Signal | Evidence |
| --- | --- | --- |
| Automation | 🟢 | Roughly 90% of setup steps above become scripted or agent-driven |
| CEO time per new venture | 🟢 | About 45 min: answer a 10-question interview, install Docker, paste keys, approve Gate 0 |
| Cost | 🟢 | $0; runs on the Max plan |
| Risk | 🟡 | v0 kit is unproven until Red Media channel 1 runs it; the plugin versions with the kit |
| Effort | 🟡 | About 1.5 days for v0.1; the n8n generator is the biggest piece |

### Skills

| Skill | What it automates | What still needs the CEO |
| --- | --- | --- |
| `onboard` | Interviews the CEO, then writes T1–T4, the repo, CLAUDE.md, handbook and a draft org; runs `setup-infra` checks; stops at Gate 0 | 10 answers, Gate 0 approval |
| `migrate` | Snapshot, audit table, migration plan, then the wrap/shadow/cut-over loop one workflow at a time | Migration plan approval, each live cut-over |
| `setup-infra` | Checks prerequisites, writes compose file, generates the n8n key, installs the runner, registers the Task Scheduler job, runs a health check | Install Docker Desktop, n8n owner login, paste keys into `secrets/.env` |
| `prfaq-plan` | Drafts or revises the PRFAQ and phased plan from research files | Approve gates |
| `design-review` | Routes a proposal to the right reviewers, runs up to 3 rounds, escalates, logs it | Only Tier 4 items |
| `hire` | Writes a role card, rubric and gold examples, runs design review and the 2-unit trial | Only hires over the spend limit |
| `add-stage` | Scaffolds a pipeline stage: contract, worker or prompt, gate rubric, stages.yaml entry, n8n node | Nothing |
| `run-stage` | The single entry point n8n and the runner call for any judgment stage | Nothing |
| `log-decision` | Writes a T12 decision record from the session | Nothing |
| `retro` | Postmortems at day 7 and 28, the weekly retro, What Works updates | Nothing |
| `scorecard` | Builds the weekly T14 scorecard from the ledger, runs and KPIs | Reads it; decides any L2 items |
| `improve-kit` | Files a T15 proposal against this kit from any venture | Approves changes to the 10 rules |

Also in the plugin: two generic agents (`quality-gatekeeper`, `risk-reviewer`), a hook that blocks reads of `secrets/` and refuses to mark a stage `passed` without plan.md and decision-log.md, and the templates and runner as files the skills copy.

### Layout and distribution

```text
venture-kit/                      # private GitHub repo, also a plugin marketplace
  .claude-plugin/plugin.json
  .claude-plugin/marketplace.json
  skills/<skill>/SKILL.md         # 12 skills above
  agents/quality-gatekeeper.md  agents/risk-reviewer.md
  hooks/hooks.json
  templates/T1..T15, docker-compose.yml, stages.yaml
  scripts/scaffold.py  validate_contracts.py  runner.py  gen_n8n_workflow.py
  docs/kit.md  CHANGELOG.md
```

Each venture installs it once with `/plugin marketplace add {{github}}/venture-kit` and `/plugin install venture-kit`, then gets updates when the kit version bumps. The kit is tested with `claude plugin validate` and one end-to-end onboarding of a throwaway venture before anyone uses it.

### Build plan

1. Create the private `venture-kit` repo; move templates and this doc in (2 h).
2. Write the scripts: scaffold, contract validation, runner, n8n workflow generator (5 h).
3. Write the 12 skills, 2 agents and the hook (4 h).
4. Test: validate, then onboard a dummy venture end to end on ColePC (2 h).
5. Red Media adopts it in Phase 2; the other ventures migrate when the CEO chooses.

## Migration Guide: existing venture

Move an existing venture over one workflow at a time, keeping the old way running until the new one proves itself. Never rewrite everything at once. The order is: freeze what's there, write it down, put it in git, wrap what works, then replace pieces behind contracts.

### Phase M0. Snapshot and freeze (half a day)

1. Export what exists: project instructions, uploaded files, memory, key chat decisions, scripts, credentials list (names and where they live, never the secrets themselves), accounts, schedules and live jobs.
2. Save it read-only in the new repo under `archive/<date>/`. This is the rollback point.
3. List everything **live**: anything that spends money, publishes, sends messages or trades. These are the last things to move and the first things to protect.
4. Done when: nothing in the old project would be lost if the project were deleted tomorrow.

### Phase M1. Audit (1 day)

Score each part of the venture against the kit. Fill this table in `docs/migration-audit.md`:

| Kit element | What exists today | Gap | Signal | Action |
| --- | --- | --- | --- | --- |
| PRFAQ and goal | {{e.g. goal in chat only}} | {{no metrics}} | 🔴 | Write T3 |
| Phased plan and gates |  |  |  |  |
| Handbook and decision levels |  |  |  |  |
| Roles and agent files |  |  |  |  |
| Pipeline stages (J or M) |  |  |  |  |
| Contracts between stages |  |  |  |  |
| Scripts and workers |  |  |  |  |
| Scheduler |  |  |  |  |
| Gates and rubrics |  |  |  |  |
| Decision log and retros |  |  |  |  |
| KPI scorecard |  |  |  |  |
| Risk rules and kill-switches |  |  |  |  |

Also record for each existing workflow: how often it runs, what it costs, how often it fails and who or what runs it today. That sets the migration order.

### Phase M2. Map and plan (half a day)

1. Write a short **PRFAQ (T3)** for the venture as it should be after migration, and a **migration plan (T4)** where each phase moves one workflow.
2. Order workflows by risk, lowest first: docs and memory, then research and analysis, then production steps, then anything live last.
3. For each workflow, write its target: stages, J or M per stage, contracts, owning role, gate.
4. **Gate M2:** the CEO approves the migration plan as a scorecard. The scorecard must name what could break and the rollback for each phase.

### Phase M3. Move the knowledge (1 day)

1. Rewrite project instructions with **T1** and memory with **T2**. Move long notes out of memory into repo docs; memory keeps pointers.
2. Turn scattered prompts into role cards (**T8**) and the venture's style or rules into a unit bible.
3. Commit the handbook (**T7**) and **CLAUDE.md (T6)**.
4. Done when: a fresh Claude Code session in the repo can explain how the venture works without the old chats.

### Phase M4. Wrap, then replace (1–2 weeks, one workflow at a time)

For each workflow in the order from M2, run this loop:

1. **Wrap.** Put the existing script or manual step behind a contract (**T9**) without changing its logic. Add logging and a `status.json`.
2. **Shadow.** Build the new version (worker **T10**, agent role, gate **T11**). Run it beside the old one on the same inputs for at least 3 runs, or 1 week for anything live. Compare outputs.
3. **Cut over** when the new version matches or beats the old on quality, cost and failure rate. Log a decision record (**T12**).
4. **Keep the rollback** for 2 weeks: the old path stays runnable behind a flag. Then retire it and archive it.
5. One workflow in shadow at a time. If two fail at once, you can't tell which change caused it.

### Phase M5. Turn on the loop (ongoing)

1. Start the weekly scorecard (**T14**) and retro (**T13**) the week the first workflow cuts over.
2. Add the scheduler only after a workflow has run end to end twice by hand.
3. Close the migration with a retro and file improvements to this kit.

### Rules for live and high-risk systems

Anything that moves money, places trades, sends messages to customers or publishes publicly follows stricter rules:

- Migrate it last, and only after the rest of the system has been stable for 2 weeks.
- Execution stays 100% deterministic code. LLMs may research, draft or score offline, but never sit in the execution path.
- Hard limits live in code and config, not in prompts: max spend, max position, max sends per day, and a kill-switch that one command flips.
- New versions start in paper or sandbox mode and need a CEO gate to go live.
- Credentials stay in a local secrets file or vault that agents cannot read; workers get only the keys their step needs.

### Migration checklist

- [ ] Snapshot archived in the repo; live systems listed (M0)
- [ ] Audit table filled; workflows ranked by risk (M1)
- [ ] Migration PRFAQ and plan approved with rollbacks (M2)
- [ ] Instructions, memory, role cards, handbook and CLAUDE.md moved (M3)
- [ ] Each workflow wrapped, shadowed, cut over, rollback kept (M4)
- [ ] Scorecard and retro running; migration retro filed (M5)
- [ ] Live systems migrated last, with code limits and kill-switch

## Templates

Copy each block into the file named in its heading and replace every `{{PLACEHOLDER}}`. Keep headings even when a section is short; delete one only with a line in the decision log saying why.

### T1 Project instructions (Claude project settings)

```markdown
# {{VENTURE_NAME}}
Goal: {{one sentence: what we sell or make, to whom, and the target by a date}}
CEO: {{name}}. You are the COO. Run it like a company and a software project.

Standing rules (from the Venture Kit v{{KIT_VERSION}}):
- Plan before acting. Every task starts with a written plan: goal, steps, inputs, tools, success test.
- Every action is defensible: ship a decision log (what, options, evidence, why this tool). No log, no handoff.
- Design review: plan, propose, peer review, iterate (max 3 rounds, then escalate one tier), act.
- Automate the repeatable: code for mechanical steps, LLMs only for judgment.
- The repo {{REPO_URL}} is the source of truth. Memory holds pointers and decisions, not documents.
- Everything sent to the CEO is a one-screen scorecard: 🟢🟡🔴, bottom line, recommendation.
- Always improving: every deliverable ends with "What I'd improve" (self, product, system).

Money: ${{MONTHLY_CAP}}/month total. COO may approve ${{PER_TOOL}}/month per tool, ${{ONE_OFF}} one-off.
Hard limits (stop the line): {{e.g. no unsourced claims about real people; no live trades without CEO gate}}
Machine: all device work runs on {{MACHINE}}.
CEO decides (L2): {{spend over limits, launches/kills, pivots, accounts, tenet changes}}
```

### T2 Memory index (MEMORY.md)

```markdown
# {{VENTURE_NAME}}
- Goal: {{one line}}
- CEO prefs: {{e.g. concise, scorecards only, plan approved before building}}
- Plan: {{link}} APPROVED {{date}}. Current phase: {{phase}}, next gate {{date}}.
- Budget: ${{cap}}/month; COO limits ${{per_tool}}/tool, ${{one_off}} one-off.
- Repo: {{url}} on {{machine}}.
- Details by subject: company-os.md, {{phase}}-status.md, {{domain}}-rules.md
```

### T3 PRFAQ

```markdown
# {{VENTURE_NAME}}: PRFAQ  ·  {{date}}

## CEO summary
Bottom line: {{one or two sentences: what we'll do, by when, what it costs}}
| Area | Signal | Why |
| Market or niche | 🟢🟡🔴 | {{evidence + link}} |
| Platform or policy risk | | |
| Legal or financial risk | | |
| Tooling | | |
| Timeline | | |
| Revenue | | |
Decisions you need to make now: {{numbered, each with a recommendation}}

## Press release (dated {{6 months out}})
Headline: {{outcome a customer would care about}}
{{Problem the customer has. What we launched. Why it's different. A quote. The result.}}

## FAQ
Customer: Who is it for? Why choose us over {{competitors}}? Can I trust it?
Internal: What are we building? Why will it win (3 bets)? How will we know it works?
| Metric | Target by {{milestone}} | Why it matters |
What will it cost? {{estimate, marked unverified until research}}
Biggest risks: | Risk | Signal | Mitigation |

## Risk deep dive (required if legal, money or policy exposure)
Bottom line: {{is it controllable, and by what}}
| Risk | How it happens | Likelihood | Damage |
Our rules: {{selection rules, content rules, process checkpoints, who has veto}}
```

### T4 Phased plan

```markdown
# {{VENTURE_NAME}}: phased plan
Principles: plan first, defend every decision, design review before work, no phase starts until its gate passes.

## Phase 1: Research ({{dates}})
Goal: know what wins and which tools can produce it.
Deliverables: competitor teardown ({{n}}), demand data, customer voice, tool scorecard, positioning, backlog of {{n}} scored items.
Exit: each deliverable as a scorecard. Gate 1 (CEO): positioning, name, tool stack, monthly budget.

## Phase 2: Implementation ({{dates}})
Goal: a pipeline that has produced one pilot.
Deliverables: repo, role cards, contracts, workers, gates; pilot run end to end; cost and time per stage.
Exit: pilot passes every rubric at 8/10+. Gate 2 (CEO): approve pilot.

## Phase 3: Testing and launch ({{dates}})
Goal: ship {{n}} units and learn. CEO reviews each. Scheduler added after 2 clean manual runs.
Exit: metrics vs targets. Gate 3 (CEO): scale, adjust or pivot.

## Phase 4: Scale and autopilot
Goal: run without the CEO. Remove per-unit review after {{4}} clean units in a row. Alerts only on failure.
Exit: {{output}} with under {{30}} min CEO time per week. Gate 4 (CEO): next unit or venture.

## Money
Cap ${{cap}}/month · trial budget ${{trial}} · COO limits ${{per_tool}}/tool, ${{one_off}} one-off

## Decisions for the CEO
| # | Decision | When | Recommendation | Why |
```

### T5 Repo skeleton

```text
{{venture}}-os/
  CLAUDE.md                 # rules every session loads (T6)
  CHANGELOG.md              # every change to how we work
  docs/
    prfaq.md  plan.md  handbook.md  what-works.md
    decisions/              # one decision record per file (T12)
    retros/  postmortems/   # T13
    proposals/              # improvement proposals (T15)
  .claude/
    agents/<role>.md        # role cards (T8)
    skills/                 # reusable procedures
  bibles/<unit>.md          # per-unit style and rules
  examples/<role>/          # 2 gold-standard outputs per role
  contracts/<stage>.schema.json   # T9
  pipeline/
    stages.yaml             # stage order, J or M, owner, gate
    workers/<stage>.py      # mechanical steps (T10)
    prompts/<stage>.md      # judgment steps called via claude -p
  shared/                   # LLM wrapper, logging, notify, contract validation, queue
  runs/<job_id>/<stage>/    # output.json, decision-log.md, status.json (gitignored or LFS)
  ledger/costs.csv          # cost per job per stage
  config/limits.yaml        # hard limits enforced in code
  secrets/                  # gitignored; agents never read it
  archive/                  # migration snapshots
```

### T6 CLAUDE.md

```markdown
# {{VENTURE_NAME}} — read first
This repo is the company. Docs in docs/, roles in .claude/agents/, contracts in contracts/.

Before any task:
1. Read docs/handbook.md tenets and docs/what-works.md.
2. Write a plan (goal, steps, inputs, tools, success test) in runs/<job>/<stage>/plan.md.
3. If the plan touches another role's work, get its review first (max 3 rounds).

While working:
- Mechanical steps: use or write a script in pipeline/workers/. Never do by hand what a script can do.
- Validate every output against contracts/<stage>.schema.json.
- Never read secrets/, never change config/limits.yaml, never publish, spend or send without the gate.

When done:
- Write decision-log.md (what, options, evidence, why this tool).
- End with "What I'd improve": self / product / system.
- Changes to how we work go through a proposal in docs/proposals/ and a CHANGELOG line.
```

### T7 Handbook

```markdown
# {{VENTURE_NAME}} handbook  ·  v{{x.y}}
Mission: {{one sentence}}

## Tenets (higher wins on conflict)
{{Venture-specific tenets first, e.g. "Never risk more than 1% of capital per trade"}}
Then the 10 kit rules: truth and safety, quality over volume, plan first, defensible actions,
design review, one job per employee, automate the repeatable, repo is truth, always improving, CEO time.

## Decision levels
| Level | Who | Examples | How CEO hears |
| L0 | Employee | | not at all |
| L1 | COO | | weekly scorecard |
| L2 | CEO | | scorecard + recommendation |
| Stop the line | Anyone | {{triggers}} | same day |

## Money
Cap ${{cap}}/month · COO ${{per_tool}}/tool, ${{one_off}} one-off · over cap → CEO

## Hiring (COO standing authority)
Case with evidence → role card + rubric + 2 gold examples → design review → trial on 2 units → decision record + changelog.

## Culture
Nothing is set in stone. Every deliverable ends with "What I'd improve". Anyone may propose a change to anything.
```

### T8 Role card (.claude/agents/\<role>.md)

```markdown
---
name: {{role-slug}}
description: {{when to use this employee, one line}}
tools: {{only what it needs, e.g. Read, Write, Bash}}
model: {{haiku | sonnet | opus}}
---
# {{Role name}}  ·  team: {{shared | per-unit}}
I own: {{one job}}
I read: {{input contract(s) + bible + what-works.md}}
I hand off: {{output file + contract}}

## How I work
1. Plan: write plan.md (goal, steps, inputs, tools, success test). Get peer review if it touches {{roles}}.
2. Do the work. Use scripts for anything mechanical; propose a script if none exists.
3. Self-check against my rubric.
4. Write decision-log.md: each non-obvious choice, options, evidence, why.
5. End with "What I'd improve": self / product / system.

## Quality rubric (pass = avg 8/10, no item under 6)
- {{criterion 1}}
- {{criterion 2}}
- {{criterion 3}}

## Never
- Invent facts, grade my own work, spend, publish, read secrets, edit another role's files.

## Escalate to {{lead}} when
- Inputs missing or contradictory, or a gate fails twice.

## Automation check
- Before each recurring task: could code do this more cheaply? If yes, file a proposal.
```

### T9 Contract (contracts/\<stage>.schema.json)

Every handoff is a JSON document with a common envelope plus a stage-specific `payload`. Workers and agents both validate against it.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "{{venture}}/{{stage}}/v1",
  "type": "object",
  "required": ["job_id", "stage", "version", "status", "inputs", "payload", "decision_log", "created_at"],
  "properties": {
    "job_id": {"type": "string", "description": "Stable id for one unit of work, e.g. 2026-12-29-enron"},
    "stage": {"const": "{{stage}}"},
    "version": {"const": 1},
    "status": {"enum": ["pending", "running", "needs_review", "passed", "failed", "blocked"]},
    "inputs": {"type": "array", "items": {"type": "string"}, "description": "Paths of upstream outputs, with content hashes"},
    "payload": {"type": "object", "description": "{{stage-specific fields}}"},
    "decision_log": {"type": "string", "description": "Path to decision-log.md"},
    "gate": {"type": "object", "properties": {"score": {"type": "number"}, "by": {"type": "string"}, "notes": {"type": "string"}}},
    "cost_usd": {"type": "number"},
    "created_at": {"type": "string", "format": "date-time"}
  }
}
```

Job states move one way: `pending → running → needs_review → passed`, with `failed` (retry) and `blocked` (needs a human) as exits. A bump to the contract's `version` needs a migration note in CHANGELOG.

### T10 Worker (pipeline/workers/\<stage>.py)

```python
"""{{stage}} worker. Mechanical, idempotent, no LLM."""
import json, sys, time, hashlib, pathlib
from shared import contracts, log, notify  # shared library

STAGE = "{{stage}}"
MAX_TRIES = 3

def run(job_id: str) -> None:
    out_dir = pathlib.Path("runs") / job_id / STAGE
    out = out_dir / "output.json"
    inp = contracts.load_upstream(job_id, STAGE)        # validates input contract
    key = hashlib.sha256(json.dumps(inp, sort_keys=True).encode()).hexdigest()
    if out.exists() and json.loads(out.read_text()).get("input_hash") == key:
        log.info(STAGE, job_id, "skip: already done")   # idempotent: same input, same output
        return
    for attempt in range(1, MAX_TRIES + 1):
        try:
            payload = do_work(inp)                         # {{the actual step}}
            doc = contracts.envelope(job_id, STAGE, payload, input_hash=key)
            contracts.validate(doc, STAGE)                 # validates output contract
            out_dir.mkdir(parents=True, exist_ok=True)
            tmp = out.with_suffix(".tmp"); tmp.write_text(json.dumps(doc, indent=2)); tmp.replace(out)  # atomic
            log.info(STAGE, job_id, "passed", attempt=attempt)
            return
        except contracts.ValidationError as e:
            log.error(STAGE, job_id, "bad output", error=str(e)); break   # no retry on bad data
        except Exception as e:
            log.warn(STAGE, job_id, "retry", attempt=attempt, error=str(e))
            time.sleep(2 ** attempt)
    contracts.mark(job_id, STAGE, "failed")
    notify.alert(f"{STAGE} failed for {job_id}")

def do_work(inp: dict) -> dict:
    raise NotImplementedError

if __name__ == "__main__":
    run(sys.argv[1])
```

### T11 Gate rubric (pipeline/gates/\<stage>.md)

```markdown
# Gate: {{stage}}  ·  scored by {{Quality Gatekeeper | Risk Reviewer}}
Auto-reject (score 0): no plan.md, no decision-log.md, contract invalid, hard-limit breach.
| # | Criterion | 10 looks like | 5 looks like | Score |
| 1 | {{criterion}} | {{concrete}} | {{concrete}} | |
| 2 | | | | |
| 3 | | | | |
Pass: average 8/10, no item under 6. Fail twice → escalate to {{lead}}.
Calibration: scored against {{3}} reference outputs; re-calibrate when CEO overrides 2+ verdicts.
```

### T12 Decision record (docs/decisions/\<date>-\<slug>.md)

```markdown
# {{Decision}}  ·  {{date}}  ·  {{who}}  ·  Level L0/L1/L2
Context: {{what forced the decision}}
Options: A / B / C, one line each with its trade-off
Decision: {{option}} because {{evidence + link}}
Tools used and why: {{tool, alternative considered}}
Revisit if: {{signal that would change it}}
```

### T13 Postmortem and weekly retro

```markdown
# Postmortem: {{unit or incident}}  ·  {{day 7 | day 28 | incident}}
Scorecard: {{core KPIs with 🟢🟡🔴}} · cost ${{x}} · CEO minutes {{x}}
What worked / what didn't: {{one line each}}
Root cause (blameless): {{cause}}
What I'd improve: self / product / system
Proposals filed: {{links}}

# Weekly retro  ·  {{week}}
KPI scorecard: {{link}}
Keep / Stop / Try next: {{one line each}}
Proposals: adopted / testing / declined, with reasons
What Works changes: added / confirmed / retired
OS version: v{{x.y}}, changelog lines this week
```

### T14 KPI scorecard (weekly, to the CEO)

```markdown
# {{VENTURE_NAME}} scorecard  ·  week of {{date}}
Bottom line: {{one sentence}}

| KPI | This week | 🟢 | 🟡 | 🔴 | Signal |
| {{core outcome 1, e.g. revenue, conversion, CTR, win rate}} | | | | | |
| {{core outcome 2..6}} | | | | | |
| Cost per unit | | under ${{x}} | | over ${{y}} | |
| CEO minutes per unit | | under {{30}} | | over {{60}} | |
| Gates passed first try | | 70%+ | 50–70% | under 50% | |
| Incidents (policy, legal, money) | | 0 | 1 minor | any major | |
| Improvements adopted | | 2+ | 1 | 0 | |

Decisions needed: {{none | numbered, each with a recommendation}}
Portfolio rule: double down at 🟢 on 4 of 6 core for 4 weeks · fix at 🔴 on 2+ for 2 weeks · shut down or pivot after 2 failed fix cycles (CEO call)
```

### T15 Improvement proposal (docs/proposals/\<date>-\<slug>.md)

```markdown
# Proposal: {{title}}
From: {{role}} · Affects: {{files or roles}} · Level: L1 or L2
Problem: {{with evidence}}
Change: {{exact edit}}
Expected effect: {{metric and size}}
Test: {{run on next N units; keep if gate scores or KPIs hold}}
Risk if wrong: {{}} · Easy to undo: yes/no
```

## Appendix A: worked example, Red Media channel 1

Red Media (faceless YouTube documentaries on business collapses) is the first venture built on this kit. How each kit element was filled:

| Kit element | Red Media's version |
| --- | --- |
| PRFAQ and risk deep dive | [PRFAQ and phased plan](https://claude.ai/artifact/KTJjeX5ofkgYYriQYh8Dft): press release dated June 2027; legal deep dive with topic rules (closed stories with court records only, no outside footage, no AI likeness of real people) |
| Phased plan and gates | Research Dec 17–21 (Gate 1), Implementation Dec 22–28 (Gate 2), video 1 on Dec 29, 8 videos by Jan 25 (Gate 3) |
| Handbook | [Company OS](https://claude.ai/artifact/WcgajBzxpsMFLWH2mQXwKg): 11 tenets, L0–L2 decision levels, $100/month cap, COO limits $25/tool and $50 one-off |
| Shared roles | Research Analyst, Fact Checker, Legal and Compliance Reviewer (veto), Quality Gatekeeper, Analyst, Ops and Finance |
| Per-unit roles (per channel pod) | Showrunner, Scriptwriter, Editor, Hook and Title, Packaging and SEO, Visual Director, Voice Producer, Video Assembler, Shorts, Community |
| Unit bible | Channel Bible: promise, audience, angle, narrator voice, structure, pacing, visual, title and thumbnail rules |
| Pipeline, J stages | Topic brief, fact sheet, script, edit, hook and titles, shot list, legal checks, gate scores |
| Pipeline, M stages | YouTube stats pulls (`yt_stats.py`), outlier and comment analysis, TTS, asset fetch, render, upload |
| Orchestration | [Harness scorecard](https://claude.ai/artifact/Srztd9ZrsY61xbqJPHNY97): Claude Code on the Max plan for judgment; self-hosted n8n added in Phase 3 |
| KPIs | CTR 5%+, average view 40%+, 30-second hold 70%+, 1,000+ views in 7 days, 5+ subs per 1,000 views, uploads on schedule |
| Portfolio rule | Channel 2 launches when channel 1 is green on 4 of 6 core KPIs for 4 weeks |

## Appendix B: high-risk domains (trading example)

For ventures where a mistake loses money directly, the kit adds a hard boundary between thinking and doing.

| Zone | Who works there | Allowed | Never |
| --- | --- | --- | --- |
| Research | Agents + scripts | Strategy ideas, sentiment parsing, backtest analysis, reports | Access to broker keys or the live account |
| Validation | Scripts only | Backtests, walk-forward tests, paper trading for {{N}} weeks | Skipping paper trading |
| Execution | Deterministic code only | Order routing, position sizing, risk checks from `config/limits.yaml` | Any LLM call in the order path |
| Control | CEO | Go-live gate, limit changes, kill-switch | Limit changes by agents or the COO |

Hard limits in code: max loss per day, max position size, max orders per minute, and a kill-switch that flattens positions and stops the service with one command. Any breach stops the line and alerts the CEO at once.

## Changelog

The kit is versioned like software. Any venture can propose a change with T15; the COO of the Red project reviews it, and the CEO approves changes to the 10 rules.

| Version | Date | Change | Why |
| --- | --- | --- | --- |
| v0.1 | 2026-12-16 | Added Infrastructure setup (n8n 3.x in Docker, local runner, headless Claude, secrets, backups, monitoring) and the Venture Kit plugin proposal | Cole: the kit must be a full setup guide, and setup should be almost fully automated |
| v0 | 2026-12-16 | First draft: core model, portable culture and operating rules, Setup Guide, Migration Guide, 15 templates, two appendices | Cole: make the Red Media structure portable so new ventures can start on it and existing ones can migrate |

Planned for v1, after channel 1's Gate 3 (Jan 25): replace estimated times with measured ones, add the real `/shared` library and n8n workflow template, and update anything the first 8 videos prove wrong.
