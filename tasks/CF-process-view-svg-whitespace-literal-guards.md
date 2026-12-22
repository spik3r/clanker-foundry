---
id: CF-process-view-svg-whitespace-literal
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Preserve significant literal spaces in lifecycle process-view SVG text

## Implementation claim

Byte owns this task record, `modeling/lifecycle/processview/svg.go`,
the new `modeling/lifecycle/processview/svg_whitespace_test.go`, and
this task's own new immutable Project Memory source and events. The
previous process-view implementation and CLI repair claims are complete
and explicitly released. Other review surfaces and tasks remain excluded.

A valid guard comparing a value with two consecutive ASCII spaces is
visually indistinguishable from one comparing a value with a single space
because SVG's default text whitespace handling collapses the literal.
Preserve significant rendered ASCII spaces by conditionally emitting the
XML namespace attribute `xml:space="preserve"` on individual text elements
whose actual emitted string has adjacent ASCII spaces or begins or ends
with an ASCII space. Leave ordinary text elements byte-identical. Do not
change expression spelling, escaping, wrapping, layout, JSON projection,
models, generated fixtures, schema, HTML renderer, docs, workflows,
dependencies or other files.

Add focused tests parsing the SVG with an XML decoder, checking the actual
XML namespace attribute, exact literal text for single and repeated spaces,
leading/trailing spaces and escaped characters, plus wrapped boundary
cases. Demonstrate the focused test fails before the fix, then passes.
Run actual pinned Go 1.27.3 native lifecycle race tests, vet, formatting,
repository pack/whitespace and committed Project Memory validation.
Compare the three existing stock model SVG identities before and after,
and verify the visual distinction with the available native SVG renderer.
This is a static visual review correctness fix, not execution or approval.
