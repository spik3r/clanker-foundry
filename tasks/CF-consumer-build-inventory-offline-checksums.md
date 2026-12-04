---
id: CF-consumer-build-inventory
status: in-progress
owner: Foundry inventory contributor
repositories: [spik3r/clanker-foundry]
---

# Record deterministic consumer build checksums

## Implementation claim

Own `scripts/build-inventory.mjs`, `tests/build-inventory.test.mjs`,
`docs/consumer-pipeline-gates.md`, `.github/workflows/validate.yml`, this
canonical task record, and the new immutable Project Memory evidence only.
Emit the existing build inventory format for a private, stable build
directory. Check complete entries in global byte order, including files
added after the initial observation. Refuse unsupported paths and
filesystem entries without publishing a partial inventory. Document the
capture procedure and run the focused tests in existing validation.

Leave the receipt verifier, evidence schema, models, generated source,
consumer repositories, runtime and deployments unchanged. A before/after
inventory comparison is not provenance or per-response attestation.
