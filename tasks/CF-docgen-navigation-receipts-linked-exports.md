---
id: CF-docgen-navigation-receipts
status: in-progress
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
