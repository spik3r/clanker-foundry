---
id: CF-docgen-procedure-receipts
status: in-progress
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
