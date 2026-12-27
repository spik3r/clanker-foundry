---
id: CF-prepare-input-labels-v1
status: in-progress
owner: Byte (Foundry coordinator delegation)
repositories: [spik3r/clanker-foundry]
depends_on: [CF-operator-entrypoint-v1]
---

# Identify unreadable inputs in foundry prepare

## Implementation claim

Report the fixed built-in flag for a refused file read in `foundry prepare`.
Keep exit 2, empty stdout, input read order, and existing refusal and request
semantics. The diagnostic must omit paths, file contents and underlying errors.

Scope: `modeling/lifecycle/internal/operatorcli/prepare.go`,
`modeling/lifecycle/internal/operatorcli/contract_test.go`,
`modeling/lifecycle/internal/operatorcli/dispatch_test.go`,
`modeling/lifecycle/internal/operatorcli/native_parity_test.go`,
this record, and its new immutable Project Memory files.
