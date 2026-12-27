---
id: CF-tuicases-key-diagnostics-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Distinguish record keys in TUI case diagnostics

## Implementation claim

Byte owns this diagnostic follow-up to the completed CF-tuicases-field-set-v1
implementation on base cf1cbfed56ed95084dab482f55580e56cc73c2cb. Limit
the follow-up in `modeling/tui/cases.go` to quoting field names and choosing
a deterministic key when several values exceed the limit. Add native
command regression tests in `modeling/tui/cmd/tuicases/diagnostics_test.go`.
Only this task and its immutable Project Memory records are also in scope.

Keep exact field matching, identity validation, exit codes, empty refusal
stdout and valid generated output unchanged. Cover joined names, punctuation,
newlines and reordered inputs through validate and check. Compare all four
fictional example suites and generated files against the base. Run offline
Go checks, pack validation and committed Project Memory validation. Keep the
candidate local for independent review. Do not change schemas, snapshots,
dependencies, templates or other workstreams.
