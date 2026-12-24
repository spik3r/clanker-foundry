---
id: CF-field-notes-procedure
status: completed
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

## Integration closeout

[PR #271](https://github.com/spik3r/clanker-foundry/pull/271) merged as `50a6d2db0cbd22a583a915fb7fcbc2e213302d2a`, with exact reviewed head `9a0e1ab23701cff57050a4578280cd09c6731d01`. Original complete event `44843a09-0054-48c6-8598-997c3eda87a1` (run `1f94d20b-d3b1-4ef2-a0a2-12fd914a868d`, source revision `14ce910740057d57cc292663bdf15762c0495017`) is retained. The merge is an ancestor of main and all 2 completion snapshot path blobs and modes were independently rechecked against current main before closeout. Exact PR-head and merge-push workflow counts were 10/10 and 10/10 successful, respectively (PR: project-memory-conformance 47649745810, validate 47649745938; push: project-memory-conformance 47654981023, validate 47654981044).

The original completion records the exact Markdown procedural-order oracle and a middle-step swap passing baseline but failing the new assertion. Native outputs were separate hosted gates. The bounded test is integrated; this does not close other document acceptance claims. This closeout changes task metadata only; no new product verification or release is claimed.
