---
id: CF-consumer-validator-reproduction-v1
status: completed
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Make dual-language consumer proof repeatable

## Implementation claim

Document one reusable pinned consumer gate for the existing JSON boolean
profile: model and generated Go/TypeScript identities, actual consumer
checks, independent literals, and a falsifiable stale artifact control.
Reuse the offline review format and standard detached checksums. Add only a
read-only receipt verifier; no new schema, site changes, or deployment.
