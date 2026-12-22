---
id: CF-sequence-visible-label-receipts
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Verify generated sequence diagram visible labels against the model

## Implementation claim

Byte owns the new `modeling/gencontract/sequence_visible_labels_test.go`,
this task record, and its own new immutable Project Memory source and
events. Existing generator, conformance harness, registry, catalog and
semantic tests, sequence tests, models, fixtures, dependencies, schema,
docs, workflows and every other task remain unchanged.

Run registered diagramgen through cached native CLI validate, generate and
check for the two stock sequence examples, checkout and retry. Require
exact SVG namespace/direct visible label ownership for every participant,
message, note and frame ID, including no missing, duplicate, extra or
wrong-class text. Compare source model labels to the actual visible
text nodes, not merely their data attributes or length. Honor the
documented message/frame truncation and note/participant wrapping:
independent literal Checkout expectations and reviewed Retry truncated
labels; retain actual ordered tspan words. No pixel-layout or broad UML
conformance claim.

In four separate disposable Checkout output copies, swap the Customer/Web
app participant labels, swap Place order/Charge card message labels,
change the card accepted frame text to card declined, and change the
confirmed note text to cancelled. Each fault changes visible text alone;
reverse substitution restores exact bytes. Require the same independent
visible text oracle to reject each, while original output passes.
Existing native geometry tests were observed to accept all four, and
native Inkscape PDF extraction showed the changed visible content. Ordinary
artifact drift is distinct from independent semantics and must stay intact.

Run pinned Go1.27.4 full conformance race suite, vet, format and repository
pack/whitespace checks, plus genuine committed Project Memory validation.
No runtime/model/renderer change, new dependency, browser claim,
consumer deployment or release.
## Integration closeout claim

Owner: Byte, for this task's integration record only. Record only the already
merged bounded implementation from PR #285 as completed in this canonical
record. Exact writable paths are this task record and its own new immutable
Project Memory source/events. Preserve every original claim, source, event,
implementation product and other task. Do not assign or close any other work
or imply deployment or release authority.

Register the independently reviewed committed closeout claim and start a
genuine new run scoped only to this task record before changing its status or
appending the integration receipt. Verify actual PR merge, current product
identity, prior sole complete frontier and required CI, then run pack,
whitespace and committed lifecycle validation.
