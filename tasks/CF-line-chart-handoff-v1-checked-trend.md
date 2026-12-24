---
id: CF-line-chart-handoff-v1
status: completed
owner: Byte checked chart delivery worker
repositories: [spik3r/clanker-foundry]
---

# Extend the checked chart handoff to one numerical line chart

## Implementation claim

Owner: Byte checked chart delivery worker. Planning base is exact
Foundry `dc9a3ca72162f635c0ae4bd9ab02db9fddea192d` (#293), using
the independently qualified existing Tesserae renderer at
`dc213003c107b24dafc8ceeb6e621f9a80ab7090`. Recheck both heads,
exact postmerge workflows, ownership and independent source approval before
starting. The CF-chart-handoff-v1 owner hands off only its existing
chart_handoff.py and test_chart_handoff.py to this narrow successor;
the discovery owner explicitly returns only the chart-handoff.md guide
and allows only the three checked-chart route wording edits below after
the #293 postmerge gate. Preserve both earlier canonical owners, status,
claims, source and events; no blanket release or closeout.

Writable scope:

- `skills/documentation-pipeline/scripts/chart_handoff.py`
- `skills/documentation-pipeline/tests/test_chart_handoff.py`
- `skills/documentation-pipeline/chart-handoff.md`
- `docs/generation-examples.md` (only the checked-chart link wording)
- `skills/dashboard-authoring/SKILL.md` (only the checked-chart link wording)
- `skills/documentation-pipeline/SKILL.md` (only the checked-chart link wording)
- This task at `tasks/CF-line-chart-handoff-v1-checked-trend.md`
- New immutable source/event files under
  `.project-memory/tasks/CF-line-chart-handoff-v1/`

Extend the existing checked chart handoff to exactly one existing
dashboard/v1 HTML line widget, one referenced dataset, one layout
position, two to seven short, unique, visibly exact categories, one
or two distinct short numeric series labels, finite whole counts
0 through 999999, and exactly one existing documentation/v1 chart
figure PNG immediately followed by its native editable exact values
table. Preserve original authored report bytes, figure metadata and
table. No missing or inferred values, fractional source values, line
chart with only one point, omitted, shortened, collapsed or ambiguous
labels, multiple widgets, figures, arbitrary URL/HTML/SVG, generic
renderer, new model/schema, UI/CSS, interpolation or external data.
Use only existing checked native diagramgen source/bundle, exact
Tesserae tracked tree snapshot, tool identity, private staging,
fixed presentation/capture, file limits, no-overwrite and fresh
independent check machinery; do not hand-write chart geometry.

Keep existing checked bar behavior and `foundry-chart-handoff/v1`
receipt shape and bytes unchanged in the same held environment:
bar still admits one to seven categories; its chart payload acquires
no new kind or axis metadata, capture and receipt recipe stay identical.
Use explicit line kind only for the line path and a separate
`foundry-chart-line-handoff/v1` receipt with exact lineage and
actual line-specific observed axis/legend facts; never silently
reinterpret an old bar receipt as a line receipt or vice versa.
A fresh line check independently reconstructs source/native bundle,
view, renderer and capture and byte-compares full receipt, PNG and
report plus exact inventory; reject stale valid PNG even when its
digest has been altered to match the supplied receipt. Existing
stable local directories/no concurrent writers and trusted isolated
tooling limitations remain; no portable exact-byte assurance,
publication, signing, factual-evidence or network/OS sandbox claim.
Do not install tools or silently repin other integrations.

Use the existing Tesserae renderer at its explicit clean reviewed
snapshot. Select only the actual `svg.ts-view-plot` as the data plot;
distinguish one single-series color swatch from the two decorative
multi-series legend SVGs introduced by #117, and verify expected
plot and legend inventory. Match actual ordered polyline vertices
and circle points to every original category center and source value,
verify circle visibility and each series' actual stroke color,
width and dash pattern against its existing legend (single swatch
matches stroke color, dual line samples match stroke/width/dash and
distinct patterns). Refuse unexpected shapes, missing points,
altered polyline, mismatched legend or bounds/clip/axis-label drift.
Use finite Decimal tick text for the observed rendered axis, not
integer-only tick parse or an assumed zero baseline. Integer source
counts can yield fractional tick labels; check ordered ticks and
actual uniform vertical scale, covered source range, expected
per-value positions, zero-axis presence/location if and only if
observed range covers zero, and singleton all-zero scale explicitly.
Do not synthesize a scale or renderer. Preserve existing exact
category and text bounds, title, legend, native values table,
fixed crop and same-environment capture checks.

In chart-handoff.md explain the narrower accepted line route and use
of the existing CLI/alternate reviewed model with exact adjacent table.
Preserve existing stock bar Bash blocks byte-identical, including
the merged export-attribute and converter clarifications; no new
duplicate flow or global install. In the other three discovery files
change only checked-bar link wording to supported checked bar or
line, maintaining existing relatives, fences and all other content.
Document line axis may start above zero (including near-max decimal
ticks), author should disclose nonzero scale in caption/alt as
appropriate; singleton all-zero/overlapping series and tiny values
may not be separately visually discernible, and mobile raster
labels remain tiny. Retain exact native table and companion reviewed
full-size Tesserae browser view. No Word or Google Docs live viewer
qualification.

## Validation and delivery

Before any maintained edits, verify live exact main and qualified
renderer, all postmerge checks and the explicit path-limited owner
handoff, independently review and commit this exact prospective
claim, register pinned source, record a genuine v2 start. Preserve
all existing source/event and legacy bytes. Do not use old
feasibility receipts as new implementation lifecycle evidence.

Use actual held diagramgen built from reviewed Go 1.27.4 source,
verified Node 24.24.0, Chromium 159.0.8154.6, Playwright 1.62.0
and Tesserae dc213003. Test existing exact bar stock and equal-total
swapped models BEFORE and AFTER using identical held tool executable
identities and original source/report bytes, unchanged receipt/PNG
and report bytes and old forged stale receipt refusal. If the cloud
recycles, establish a fresh same-tool before/after baseline from
the exact old merged script instead of comparing unrelated executable
hashes. Preserve existing bar validation and full suite.

For line, run actual native validate/generate/check and fresh
Tesserae render, positive prepare/check/prepare-repeat with exact
report/PNG/receipt bytes on seven independently qualified cases:
single and two-series stock trend, equal-total swapped shipped
values, all-zero dual series, flat positive single, two categories
999998/999999 with fractional ticks and mixed 0/1/near-max/max.
Verify exact source/view/manifest/HTML/renderer identities and
actual plot and separately scoped legend geometry/styles. Negative
controls include native-valid one-point, long/duplicate/collapsed/
omitted categories, invalid counts/unsupported widget, source/table
drift, altered marker or polyline with correct table, altered dash/
legend, mismatched zero axis/Decimal mapping, cross-kind receipt,
unsafe input/inventory, renderer snapshot/identity errors, PNG/
receipt tampering and staging cleanup. Show ordinary docgen accepts
a valid same-filename swapped line PNG, but actual new independent
line check refuses even a forged matching PNG hash receipt and
leaves inputs/handoff unchanged. Exercise full original bar tests.
Synthetic subprocess tests are not native output evidence.

Use verified Pandoc 3.14 and Typst 0.15.1 for actual native Markdown,
HTML, Word and PDF line reports. Verify exact media bytes/relationship,
alt/caption and native table values, actual PDF and image placement,
narrow/desktop HTML and full-size chart readability, scale and
overlap caveats. Distinguish actual viewer checks from file
structure. Keep the merged guide bar literal commands unchanged
and replay independently where appropriate; record actual checks
and unavailable tools honestly. Check the three relative links
resolve canonical guide through existing standalone skill roots.
Run focused/full documentation tests, existing pack/whitespace,
exact current-base committed Project Memory validation and normal
hosted CI. No changes to workflow, dependencies, other files/
claims/skills/source snapshots, publishing or deployment. Independent
review of exact staged diff, bar compatibility and real native
line evidence before completion, actual server verification and
root gate for ordinary PR; worker does not merge.

## Integration closeout claim

Owner: Byte checked chart delivery worker. Record only the merged bounded implementation from PR #294 as completed in this canonical task record. Preserve every original claim, source snapshot and event. Before changing status, verify the sole complete frontier `86b6dba7-4f96-430f-9af2-31d5ed65a40b`, exact PR head `36b0bcb8098086027493f7530633c1c4c3d1074c`, merge `532398b22d6379354c39c60a68d6053bb2bc32aa` as an ancestor of current main, and the completion snapshot's seven maintained path blobs and modes still matching current main. Require successful exact-head PR and postmerge workflow receipts. This metadata-only claim changes only this task record and its own append-only Project Memory source and events. It does not modify the product, tests, prior CF-chart-handoff-v1 or CF-checked-chart-skill-routing-v1 records, ownership or claims of other tasks, installation, publication or deployment. It does not close any parent acceptance or confer release authority.

## Integration closeout

[PR #294](https://github.com/spik3r/clanker-foundry/pull/294) merged as `532398b22d6379354c39c60a68d6053bb2bc32aa`, with exact reviewed head `36b0bcb8098086027493f7530633c1c4c3d1074c`. Original complete event `86b6dba7-4f96-430f-9af2-31d5ed65a40b` (run `88046bad-38eb-4d10-8508-1655a6aa0974`, source revision `c41026ef45e896ccae6aedb0fbc8f74699b4fb97`) is retained. The merge is an ancestor of main and all seven original completion snapshot path blobs and modes were independently rechecked against current main before closeout. Exact PR-head and merge-push workflow counts were 11/11 and 11/11 successful, respectively (PR: validate 51510522787, project-memory-conformance 51510522671, standalone-skills-install 51510522668; push: validate 51511169459, project-memory-conformance 51511169360, standalone-skills-install 51511169363).

The original completion records 54/54 documentation integration tests, seven real line-chart prepare/check/repeat cases, same-tool stock and swapped bar receipt compatibility, and 29 real browser mutation refusals, with actual native report outputs. This metadata-only closeout records those historical checks; no new product verification, release, or other-task closeout is claimed.
