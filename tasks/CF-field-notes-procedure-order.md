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

## Integration closeout claim

Owner: Byte. Record only the merged bounded implementation from PR #271 as completed in this canonical task record. Preserve every original claim, source snapshot and event. Before changing status, verify the sole complete frontier `44843a09-0054-48c6-8598-997c3eda87a1`, exact PR head `9a0e1ab23701cff57050a4578280cd09c6731d01`, merge `50a6d2db0cbd22a583a915fb7fcbc2e213302d2a` as an ancestor of current main, and the completion snapshot's 2 maintained path blobs and modes still matching current main. Require successful exact-head PR and postmerge workflow receipts. This metadata-only claim changes only this task record and its own append-only Project Memory source and events. It does not modify the product, existing tests, ownership of other tasks, installation, publication or deployment. It does not close any parent acceptance or confer release authority.
