---
id: CF-architecture-review-cue
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Point architecture reviewers to full label changes

## Implementation claim

Byte owns this task record and `templates/diagrams/README.md`. At the step
where a reviewer opens the generated picture, link to the existing architecture
version comparison. Explain why it helps for changed labels with a stable ID.
Do not change the models, comparator, generator, layout, tests, or output.

Check the exact destination section, the documented command and its scope
against the actual comparator and example. Verify that a wrong section fragment
fails the link check. Run the pack and committed Project Memory checks.
