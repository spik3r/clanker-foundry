---
id: CF-chart-handoff-v1
status: in-progress
owner: Byte checked chart delivery worker
repositories: [spik3r/clanker-foundry]
---

# Bind a checked numerical bar chart to a documentation figure

## Implementation claim

Owner: Byte checked chart delivery worker. The planning base is Foundry
`5125473f8bc432028f16fb35b752156b8e2cb4f8`, after the six-task
closeout. The independently qualified presentation source is Tesserae
`dc213003c107b24dafc8ceeb6e621f9a80ab7090`. Recheck both exact
heads, qualification and ownership before starting. Writable product scope:

- `skills/documentation-pipeline/scripts/chart_handoff.py`
- `skills/documentation-pipeline/tests/test_chart_handoff.py`
- `skills/documentation-pipeline/chart-handoff.md`
- This task at `tasks/CF-chart-handoff-v1-checked-bar-raster.md`
- New immutable source/event files under
  `.project-memory/tasks/CF-chart-handoff-v1/`

Prepare and independently check one existing documentation/v1 report
containing exactly one chart figure at a safe relative lowercase PNG
path, immediately followed in the same section by an editable exact
values table. Preserve the original report bytes, including authored alt,
caption, figure location/path and table. Admit only an existing validated
dashboard/v1 HTML source with exactly one bar widget, one referenced
dataset and one layout position; one to seven short, unique and visibly
unambiguous categories, one or two uniquely labelled numeric series,
and finite whole counts from 0 through 999999. Refuse unsupported
profiles, targets, figures, multiple widgets/assets, missing, rounded
or inferred values, duplicated categories/labels, omitted, abbreviated
or ambiguous visible category labels, and mismatched table header,
row/column order or canonical values. Scope does not include line charts,
arbitrary SVG/HTML, other chart types, general media, recurring binding
or a new model. Check original and staged source against the intact
native diagramgen HTML/model/manifest bundle, exact manifest inventory,
digests and canonical/source identity. Use the checked model for the
numeric comparison; verify the original report's adjacent native table
against that exact selected source, not raster pixels or a total.

Generate a fresh tesserae-view projection from the checked source,
validate exact chart identity, categories, series and values, then
render with the existing static Tesserae CLI at an explicitly verified,
clean reviewed commit/snapshot and exact Node tool. Apply only fixed
Foundry palette/light presentation options. Verify the held diagramgen,
Node and Chromium executable SHA-256/version and Playwright version;
no implicit downloads, package installation, user browser/profile use,
caller-supplied browser options, URL, markup or selectors. Render the
fresh locally generated HTML only in a private offline browser context,
fixed print media, locale/timezone, viewport and device scale; wait
font readiness. Refuse unexpected requests, unrecognised chart
structure, mismatching exact values, label and legend order, marks,
zero baseline, expected per-value geometry, ambiguous/truncated
category ticks, or missing/clipped layout. Capture the one known
rendered card from its title through complete plot and legend, excluding
the browser values table, only after verifying the observed clip bounds.
No new CSS, UI, chart drawing logic or bare SVG extraction in Foundry;
Tesserae remains the reusable renderer. Browser capture is not a
network or OS sandbox; document and qualify the trusted local tool
recipe and fixed environment explicitly. Do not present browser
screenshot pixel density as physical DPI or a readability guarantee.

Prepare in private staging and publish only the fresh target directory
containing unchanged report.json, its generated PNG at the specified
path, and a separate versioned receipt. Bind actual source, canonical
identity, native manifest/file inventory, fresh raw and styled view,
rendered HTML, exact figure and adjacent table locations/metadata,
renderer source revision and tool identities, fixed capture recipe and
observed dimensions, and PNG bytes/digest to that receipt. Revalidate
the prepared report with existing docgen. Reject existing, dangling,
symlink or overlapping inputs/targets, unexpected inventory and
partial outputs. Require stable local directories and no concurrent
writers; this is not a race-free filesystem transaction. No overwrite.

Check must independently repeat native validation/check/export,
presentation rendering and capture in fresh private scratch, compare
the regenerated full receipt, PNG and report bytes and exact directory
inventory, and revalidate the checked report. Do not trust supplied
hashes alone. A stale valid swapped image, even with a rewritten
self-consistent receipt, must fail. Checking does not modify input or
handoff bytes. Identity/hash and same-environment reproduction are not
portable exact-byte assurances or evidence/publication approval. Any
drift or unavailable prerequisite fails honestly.

Keep existing figure_handoff.py/test/guide, docgen, all existing
skills/catalogue, native generators, schemas, templates, UI, Tesserae,
dependencies, tools versions, workflows, deployment, publication,
other canonical tasks and legacy Project Memory unchanged. Existing
small read-only helper functions may be reused only after explicitly
checking the existing behavioural contract and independent tests;
no coupling to private SVG/Inkscape-specific assumptions, no new shared
API or changes to old helpers under this claim. If renderer main changes,
requalify the exact reviewed renderer snapshot before using it; do not
silently repin unrelated integrations. No global installation.

## Validation and delivery

Before maintained edits, verify exact current main, explicit ownership
and independent prospective source review, commit this exact claim,
register its pinned bytes and record a genuine v2 start. Preserve
existing source/event and legacy history.

Exercise strict source/profile/bundle/model and report/table checks,
unsafe paths, symlinks, collisions, missing/unexpected files, tool and
renderer identity, dirty source, output bounds, requests, title/legend/
label/mark/geometry/table mismatches, unexpected/invalid PNG framing,
capture failure, changed report/receipt/inventory, failure cleanup and
untouched inputs. No subprocess-mocked test is native output evidence.
Use actual verified Go 1.27.4, Node 24.24.0, Playwright 1.62.0,
Chromium 159.0.8154.6 and reviewed source snapshots for the actual native
witness. Verify stock operations one-bar subset and swapped shipped
values with equal totals, all-zero seven-category/two-series, one
category/series at 999999, mixed zero/one/near-max/max, and rejected
long/truncated, duplicated and eight-category layouts. Check actual
native mark text, browser exact values table, tick/legend/category
order and per-value bar geometry with independent observations.
Complete actual positive prepare and check with fresh repeated
same-environment capture and exact byte equality. Demonstrate ordinary
docgen accepts a valid swapped PNG at the same filename but new
independent check refuses it even with a recomputed matching receipt.
Verify stale native check rejects and preserves its input. Verify
Pandoc 3.14 and Typst 0.15.1 actual Markdown/HTML/Word/PDF outputs:
image bytes/relationships/alt/caption, exact native table values,
physical placement, narrow and desktop HTML and actual PDF visuals;
report mobile raster-label and subpixel tiny-value limitations,
companion full-size reviewed Tesserae view, and absence of Microsoft
Word or Google Docs viewer qualification. No portable-render claim.

Run focused tests, existing #289 figure handoff and documentation
regressions, packing/whitespace and full exact-current-main committed
Project Memory validation. Keep the existing discovery workflow; the
real native browser test is qualified separately with its actual held
toolchain, not a new hosted dependency or silently skipped test.
Independent reviewer verifies exact final diff, native evidence and
committed source/event/claim. After root gate publish a bounded PR and
verify remote exact tree, ancestry and CI. Worker does not merge.
