---
id: CF-prepare-leaf-types-v1
status: in-progress
owner: Codex implementation
repositories: [spik3r/clanker-foundry]
depends_on: [CF-prepare-input-labels-v1]
---

# Cover non-file leaves in prepare refusals

## Implementation claim

Add regression coverage proving that `foundry prepare` rejects directory and
symlink input leaves with the fixed role-specific diagnostic, exit code 2 and
empty stdout. Keep production behavior and input ordering unchanged.

Scope: `modeling/lifecycle/internal/operatorcli/dispatch_test.go`, this task
record, and new immutable Project Memory source and event records.
