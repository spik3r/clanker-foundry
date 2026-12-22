---
id: CF-docgen-navigation-receipts
status: completed
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Verify exact native documentation navigation destinations

## Implementation claim

Byte owns the new
`skills/documentation-pipeline/tests/test_docgen_navigation_outputs.py`,
this task record, and this task's own new immutable Project Memory source
and events. Existing renderer, publication model, tests, README, schema,
workflow, dependencies, PDF output and all other tasks remain unchanged.

Build the stock fictional Field Notes example through the actual docgen
entry point using CI-pinned Pandoc 3.14. Freeze the four HTML navigation
edges as independent literal page, label and relative destination
expectations, checking that each file and actual unique destination H1
matches. For the linear native Word publication, check the exact two root
page internal hyperlink labels and resolve the actual w:anchor attributes
through unique native Heading1 bookmarks to the intended destinations.
Do not hardcode generated bookmark IDs or filter to expected-only links.

In separate disposable generated output copies, swap only the two root
HTML href values and separately the two Word w:anchor values without
altering visible labels or other content. Preserve all other bytes by
reverse substitution and all other ZIP member payloads. Require the same
independent exact navigation oracle to reject each wrong destination,
although the prior structural test accepts both mutations.

Run the existing unittest discovery with pinned Pandoc and Typst, pack
and whitespace checks, and genuine committed Project Memory validation.
No renderer, model, profile or publication change; these are synthetic
native documentation acceptance receipts.
## Integration closeout claim

Owner: Byte, for this task's integration record only. Record only the already
merged bounded implementation from PR #282 as completed in this canonical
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

[PR #282](https://github.com/spik3r/clanker-foundry/pull/282) merged at
`3a06a3749c70d3cb92c248ae6d5f36a7420ab5a7` from independently reviewed implementation head
`458ceb6f332279abdcab22421bcb8ca859abaabd`. Its implementation completion is
`6676f098-f648-4a42-9a61-a0daa8acef05`.

Actual pinned Pandoc3.14 and Typst0.15.1 stock native HTML/Word accepted exact destination mapping, rejected independent target-only swaps, and restored positives; full no-skip 19/19 discovery and actual remote lifecycle checks passed.
All ten PR workflows and all ten post-merge push workflows completed
successfully on the actual implementation and merge revisions.

At closeout base `3a06a3749c70d3cb92c248ae6d5f36a7420ab5a7`, the original
completion remained the sole complete frontier before closeout. Accepted
product paths retain mode 100644 and exact reviewed blobs:

- `skills/documentation-pipeline/tests/test_docgen_navigation_outputs.py`: `3a19e0e437a4fc41800ffef64082216c4f9009f3`

The implementation scope is integrated and the claim is released. This
status-only closeout does not rerun product tests, change any product
or another task, or grant deployment or release authority.
