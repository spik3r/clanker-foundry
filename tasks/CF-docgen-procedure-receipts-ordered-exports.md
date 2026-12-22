---
id: CF-docgen-procedure-receipts
status: completed
owner: Byte documentation export verification
repositories: [spik3r/clanker-foundry]
---

# Verify native procedure order in Field Notes exports

## Implementation claim

The coordinator and independent claim reviewer cleared this new additive test
path after checking current canonical documentation-pipeline claims. This task
owns only `skills/documentation-pipeline/tests/test_docgen_procedure_outputs.py`,
this task record, and its own new immutable Project Memory source and events.
Existing renderer, model, old tests, README, schema, workflows, dependencies,
PDF output and other task or lifecycle records remain unchanged.

Freeze the four intended procedure steps from the Field Notes example as literal
expectations independent of generator output. Build the actual HTML and Word
outputs using the existing docgen entry point and CI-pinned Pandoc 3.14.
Require one native HTML ordered list with exactly the four instructions in order.
For Word, isolate the procedure page by its title and verify one contiguous
sequence of four native numbered paragraphs with the same real numbering group,
ordered numbering definition and exact step order. Do not select only expected
texts from a larger list.

In separate disposable output copies, swap the middle two entire HTML list
items and Word procedure paragraphs while preserving their list structure.
Require the same oracle to reject each swapped order. Run the existing
unittest discovery and repository pack checks; record observed results,
including tool limitations, and validate genuine committed Project Memory
coverage. No model change, rendering change, new profile or publication.
## Integration closeout claim

Owner: Byte, for this task's integration record only. Record only the already
merged bounded implementation from PR #279 as completed in this canonical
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

[PR #279](https://github.com/spik3r/clanker-foundry/pull/279) merged at
`772db20b40407b9ea974a741415a150fbd97524b` from independently reviewed implementation head
`48c6e0c233f8662e1b42a8c902103e353de8d127`. Its implementation completion is
`33eebc0e-6433-45b1-883c-1d0583b76d54`.

The new native HTML and Word order checks accepted four correct procedure steps and rejected independent middle swaps. Pinned Pandoc 3.14 and Typst 0.15.1 no-skip discovery passed 15/15, and actual remote lifecycle validation passed.
All ten PR workflows and all ten post-merge push workflows completed
successfully on the actual implementation and merge revisions.

At closeout base `772db20b40407b9ea974a741415a150fbd97524b`, the original
completion remains the sole complete frontier before closeout and
`skills/documentation-pipeline/tests/test_docgen_procedure_outputs.py` retains the reviewed mode 100644 and blob
`c0092d0da05c6dfd385bb0b0620b19df8f5372ff`. The implementation scope is integrated and the claim is
released. This status-only closeout does not rerun product tests, change any
product or another task, or grant deployment or release authority.
