---
id: CF-consumer-inventory-exit
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Stop the consumer inventory walkthrough after a failed capture

## Implementation claim

Change only the inventory example and its neighbouring instructions in
`docs/consumer-pipeline-gates.md`. Guard the two comparisons on successful
inventory captures and put the separately recorded browser verdict between
the blocks. Preserve the receipt input requirements and other guide text.

Replay the exact guide snippets on synthetic matching, missing and empty
builds and on a served tree with an extra file. Run the inventory tests and
repository validator. No helper, schema, workflow, consumer, browser run or
deployment changes are part of this task.
