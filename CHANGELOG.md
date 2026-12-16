# Changelog

| Version | Date | Change | Why |
| --- | --- | --- | --- |
| 0.1.0 | 2026-12-16 | First plugin build: 12 skills, 2 agents, secrets/gate hook, scaffold, contract validation, runner, n8n workflow generator, infra check | Cole approved packaging the Venture Kit v0.1 as a plugin so setup is almost fully automated |

Tested in v0.1.0: `claude plugin validate` passed (warning: no icon); scaffold of a dummy venture (41 files, idempotent rerun, secrets generated and git-ignored); mechanical worker (idempotent skip on rerun, atomic write, ledger row); contract validation (good and bad docs); runner (health, bearer auth, unknown-stage refusal, kill switch, Claude error surfaced); guard hook (blocks secrets, blocks "passed" without plan and decision log); n8n workflow generation; infra check scorecard. Not yet tested: a real `claude -p` judgment stage, n8n import, Windows hook execution (see BACKLOG 1–3).
