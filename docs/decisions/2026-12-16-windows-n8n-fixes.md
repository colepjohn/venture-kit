# Windows and n8n fixes for v0.1.1  ·  2026-12-16  ·  Claude  ·  Level L1
Context: first run of the kit on ColePC. Each choice below came from a failure seen there.

| Decision | Options considered | Why |
| --- | --- | --- |
| Drop the shared folder between n8n and the repo; copy files with `n8n_sync.py` | Keep the mount and ask the CEO to approve it / copy through the Docker CLI | With the mount, `docker compose up` hung for over 10 minutes behind a Docker Desktop file-sharing popup. Without it the container started in under a second. |
| Create the runner credential by script | CEO pastes the token into n8n / script imports it over stdin | Removes a manual step, and the token is never shown or left in a file. |
| Pin n8n to 3.6.4 | `latest` / exact version | `n8nio/n8n:3` does not exist. 3.6.4 was the `stable` tag that day; an exact version makes upgrades deliberate. |
| Runner enforces plan, decision log and gate score | Rely on the hook only | The hook only sees Claude's file tools; the runner sees every result. |
| Stage model comes from stages.yaml, then the role card | Always the CLI default | The role card said haiku but the stage ran on opus. Estimated cost of the same stage fell from $0.51 to $0.12 (one run each, so indicative only). |
| Leave the hook active in every project | Limit it to venture repos | Narrowing a safety check is the CEO's call (BACKLOG 13). |

Revisit if: n8n 3.6.4 gets a security fix, or a stage needs files shared live with n8n.
