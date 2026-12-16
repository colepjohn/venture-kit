# Revision loops and n8n retries in v0.2.0  ·  2026-12-16  ·  Claude  ·  Level L1
Context: the ColePC test of v0.2.0 reproduced each problem below before it was fixed.

| Decision | Options considered | Why |
| --- | --- | --- |
| A stage with `feedback.json` newer than its `output.json` is not done | Hash the feedback into the input key / compare file times | Without this, the stage asked to revise reported "already passed" and did nothing. File times need no bookkeeping by the model. |
| Count loops from feedback rounds, drop `loops.json` | Separate counter / count rounds | The counter went up each time the orchestrator was asked, even if nobody had revised. |
| The runner returns a worker's failed or blocked result as HTTP 200 with a `reason` | HTTP 500 / 200 with `error` / 200 with `reason` | n8n retried both the 500 and any reply containing an `error` key: one rejection ran the worker three times and used up every loop. On a paid stage it would have paid three times. |

Revisit if: run folders start being copied between machines (file times change), or n8n changes its retry rule.
