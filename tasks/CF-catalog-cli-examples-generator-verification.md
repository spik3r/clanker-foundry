---
id: CF-catalog-cli-examples
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Exercise every model example through its registered generator

## Implementation claim

Byte owns this task record and the new test file
`modeling/gencontract/catalog_examples_test.go`. The scope is the catalog
acceptance test only; no existing task, generator, model, profile registry,
schema, documentation, rendered output or workflow is changed.

For every model example advertised in `modeling/profiles.json`, resolve the
actual generator in `modeling/gencontract/generators.json`. Reuse the harness's
binary build cache and checker in private scratch directories. Exercise the
validate, generate and check commands and require matching model identities,
manifest and tree consistency, and no unintended writes to model or working
directories. Mutate a copied flowchart's endpoint to an unknown node using a
valid identifier and unchanged profile, then require semantic refusal with
exit 2, empty stdout and no generated output. Keep existing conformance and
consumer behavior checks unchanged.

Validate with the pinned generator-contract Go toolchain and repository pack
checks; record observed results and fresh committed Project Memory validation.
