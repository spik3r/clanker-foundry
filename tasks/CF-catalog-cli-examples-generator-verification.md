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
## Integration closeout claim

Owner: Byte, for this task's integration record only. Record only the already
merged bounded implementation from PR #277 as completed in this canonical
record. Exact writable paths are this task record and its own new immutable
Project Memory source/events. Preserve every original claim, source, event,
implementation product and other task. Do not assign or close any other work
or imply deployment or release authority.

Register the independently reviewed committed closeout claim and start a
genuine new run scoped only to this task record before changing its status or
appending the integration receipt. Verify actual PR merge, current product
identity, prior sole complete frontier and required CI, then run pack,
whitespace and committed lifecycle validation.
