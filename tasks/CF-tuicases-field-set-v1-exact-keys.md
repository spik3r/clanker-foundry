---
id: CF-tuicases-field-set-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Compare TUI case record keys exactly

## Implementation claim

Byte owns this record, modeling/tui/cases.go, modeling/tui/cases_test.go
and this task's new immutable Project Memory records. The base is
2cc7066be7d6e5a2c53f94b150d1be29a818cfcd.

Reject one key such as `Name,Status` in place of two declared fields.
Compare sorted field names directly and cover the case in the existing
binding tests. Preserve valid field order independence, identity checks
and generated output. Leave the schema, templates and other generators
unchanged.

Check the native validator on the fictional browser cases, compare generated
files, run available offline Go checks and validate the pack and committed
Project Memory. Record unavailable runtime checks separately.
