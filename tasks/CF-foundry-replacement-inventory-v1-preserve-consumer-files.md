---
id: CF-foundry-replacement-inventory-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Preserve undeclared files during Foundry output replacement

## Implementation claim

Byte owns only foundrygen replacement preflight, its focused tests and CLI
documentation, this task record and its own Project Memory records.
Base main is 88bdd574e08991910da9691e8d4a7a7dcb07cd45.

Before plan or generate can replace existing output, validate the previous
manifest and check the complete existing output inventory. Refuse undeclared
files or directories and unsafe entries. Preserve ordinary regeneration when
declared files are edited or missing, and keep the existing check semantics,
wire schema and single-writer guarantees.

Use invented consumer projects and literal acceptance cases to verify refusal
and byte preservation, all-output preflight, deterministic repaired output
and successful independent acceptance. Run pinned Go tests, race and vet,
pack validation and committed Project Memory validation. Keep the branch
local and preserve the exact candidate in a verified Library Git bundle.
