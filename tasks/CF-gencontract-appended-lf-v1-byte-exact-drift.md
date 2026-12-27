---
id: CF-gencontract-appended-lf-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Check appended newlines in generator outputs

## Implementation claim

Byte owns this record, the immutable Project Memory entries for this task,
and only these files under `modeling/gencontract/` for this change:

- `conformance.go`
- `conformance_test.go`
- `cmd/refgen/main.go`
- `README.md`

Check an extra LF on each emitted file and the manifest independently of
the existing byte flip. Require exit 3, empty stdout, the exact modified
path and no repair. Reuse `check.modified`. Prove the harness detects a
tagged reference fault that ignores trailing whitespace on every path.
Keep stock generation, the existing fault controls, all profiles, schemas,
renderers, other generators and consumer examples unchanged.

Verify the stock and fault cases, formatting, race tests including registered
generators, vet, repository validation, whitespace and Project Memory.
Record any unavailable checks before review.
