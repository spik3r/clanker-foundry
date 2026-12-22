---
id: CF-catalog-cli-examples
status: completed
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
## Integration closeout

[PR #277](https://github.com/spik3r/clanker-foundry/pull/277) merged at
`e3972a73a15532f16da8733a1c56cbb7734dd857` from independently reviewed implementation head
`e0dd08c93e354068ab7659d781f7f9f49ef084a6`. Its implementation completion is
`e2d40094-ed8a-493f-87fd-7c654545176e`.

The catalog test exercised all 27 examples across 11 profiles through four real CLI binaries with pinned Go 1.27.4; the unknown-endpoint negative, full native race suite, vet and exact remote lifecycle validation passed.
All ten PR workflows and all ten post-merge push workflows completed
successfully on the actual implementation and merge revisions.

At closeout base `772db20b40407b9ea974a741415a150fbd97524b`, the original
completion remains the sole complete frontier before closeout and
`modeling/gencontract/catalog_examples_test.go` retains the reviewed mode 100644 and blob
`3b2c0899fe70026ccb496728690db208e6d5a1af`. The implementation scope is integrated and the claim is
released. This status-only closeout does not rerun product tests, change any
product or another task, or grant deployment or release authority.
