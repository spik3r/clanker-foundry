---
id: CF-tesserae-preview-walkthrough
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Make the Tesserae export example runnable

## Implementation claim

Byte owns this task record and `modeling/diagram/TESSERAE.md`. Replace the
unshipped model reference with a Node-only preview of Tesserae's checked
example export. Point separately to the consumer-owned, pinned Go replay
of the same example model. Keep the source, export and consumer checks in
Tesserae; do not alter generators, templates, fixtures, other active tasks
or deployment state.

Check the copied Node preview against the pinned consumer files, including
a wrong-directory failure without a success message. Verify the existing
Go replay and fixture pins. Run the pack validator and committed Project
Memory checks before review.
