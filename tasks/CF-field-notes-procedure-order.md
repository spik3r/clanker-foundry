---
id: CF-field-notes-procedure
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Check the published Field Notes procedure order

## Implementation claim

Byte owns this task record and `skills/documentation-pipeline/tests/test_docgen.py`.
Check the four numbered steps in the example's generated `send-update.md`
against their expected wording and order, not just the final Publish step.
Keep the model, renderer, templates, and published output unchanged.

Run the Markdown CLI test without converters. Show that swapping the two
middle instructions in a disposable output passes the old check and fails
the new one. Run the pack validator and committed Project Memory checks.
