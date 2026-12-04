---
id: CF-consumer-receipt-local-files
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Require local regular files for observed receipts

## Implementation claim

Change only `scripts/verify-consumer-receipt.mjs`,
`tests/verify-consumer-receipt.test.mjs`, and
`docs/consumer-pipeline-gates.md`. Refuse a linked or non-directory observed
root, and refuse linked or non-regular required receipt files before opening
them. Keep expected input handling, checksum order, output, and provenance
limits unchanged. The verifier still assumes no concurrent writers.

Exercise plain and relocated receipts plus synthetic file-type controls.
Run the focused tests and the repository validator. Leave producers, other
consumers, deployment, verdict and provenance checks unchanged.
