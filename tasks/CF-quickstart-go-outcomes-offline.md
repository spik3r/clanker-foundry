---
id: CF-quickstart-go-outcomes
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Check complete Go results in the offline Quickstart replay

## Implementation claim

Change only `examples/quickstart-behaviour/run-offline.sh` and its README.
Require native Go phase exit and exact declared Go test outcomes rather than
checking for one failure substring. Preserve the Go fixture, model changes,
pinned checkout, generator drift checks, and literal TypeScript checks.

Replay the unchanged Quickstart inputs under Go 1.27.3 and Node 24. Reject
an additional synthetic baseline failure and an inconsistent command exit.
Validate the repository. No real consumer, deployment, or browser tests.
