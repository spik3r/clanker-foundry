---
id: CF-figure-handoff-v1
status: completed
owner: Byte checked figure delivery worker
repositories: [spik3r/clanker-foundry]
---

# Bind a checked native diagram to a report figure

## Implementation claim

Owner: Byte checked figure delivery worker. Coordinate this bounded lane after
the installer integration completes. At planning, main is
`c3fc697aed7ab29c7497510d8fa3e120b4ffc8da`, no open PR overlaps, and the
three proposed product paths are absent from main and existing claims.

Writable product scope:

- `skills/documentation-pipeline/scripts/figure_handoff.py`
- `skills/documentation-pipeline/tests/test_figure_handoff.py`
- `skills/documentation-pipeline/figure-handoff.md`
- This canonical task at `tasks/CF-figure-handoff-v1-checked-native-raster.md`
- New immutable source/event files under
  `.project-memory/tasks/CF-figure-handoff-v1/`

Prepare and check one existing documentation/v1 report with exactly one
diagram figure at a relative lowercase PNG path. Refuse another figure, an
unsupported source or figure, unsafe path, or occupied output; never silently
drop assets. Preserve the original report model bytes, including its figure
path, alt, caption, and adjacent authored prose. Require the original source
model and intact native diagramgen bundle. Validate and check private staged
copies using the existing diagramgen command and the held tool identity.
Only convert that checked bundle's exact diagram.svg identified by the
native manifest. Do not accept external or arbitrary SVG input.

Use one reviewed local Inkscape conversion recipe, with explicit expected
version and executable SHA-256, fixed page export type PNG and 192 DPI,
and no user-supplied converter arguments or shell. Bind the checked source,
canonical model, native manifest and SVG, exact report bytes and figure
location/path/alt/caption, recipe and tool identities, and target PNG digest,
byte count, pixel dimensions and DPI to a separate receipt. Validate the
prepared report with existing docgen. Publish only the fresh handoff directory
containing the unchanged report.json, its PNG and receipt. Prepare in a private
temporary sibling directory, reject existing or symlink targets and overlapping
inputs, recheck the destination before publishing, and document that callers
must provide stable input and destination directories with no concurrent
writers. This is not a race-free transaction or sandbox. Do not overwrite.

Check shall independently revalidate/recheck source and native bundle,
repeat the fixed conversion in private scratch, verify the exact receipt,
report and PNG and validate the copied report with existing docgen.
Checking must not mutate the handoff or inputs. A stale valid PNG, including
one with an edited self-consistent hash receipt, must fail against fresh
regeneration. Record actual version/binary identity and document the
same-environment qualification; executable SHA-256 alone does not pin libraries,
fonts or the whole operating system. Do not claim portable exact bytes.

No changes to diagramgen, docgen, existing schemas, renderer, CSS, templates,
other skills/README, dependencies, version pins, workflows, deployment,
publication, or legacy project memory. Use the existing documentation model
and figure assets; no inferred alt/caption or second model. The standalone
guide explains the checked handoff, native docgen use, full-size preview and
why greater raster density does not change measured physical placement.

## Validation and delivery

Before edits, verify live main and claims, independently review this public-safe
source, commit it, register its exact pinned bytes and record a genuine v2
start. Preserve all existing source/event history and legacy bytes.

Use the existing Python standard library and isolated temporary directories.
Exercise strict report and receipt validation, missing/extra/duplicate fields,
figure type/count, unsafe paths, symlinks, absent/occupied target, conversion
failure and no partially published output, stale native source/manifest/SVG,
changed report/alt/caption/path, mismatched tool identity, altered receipt,
and stale/altered PNG even with forged matching hash. Check leaves inputs
and handoff byte-identical. Unit checks may isolate subprocess boundaries;
they must not be presented as native output evidence. Do not silently skip
required checks.

Run real public stock order process validate/generate/check, prepare/check and
same-host repeat with verified Go 1.27.4 and the observed Inkscape version/hash,
then existing docgen Markdown/HTML/Word/PDF with verified Pandoc 3.14 and Typst
0.15.1. Show the valid swapped-branch raster at the original report path passes
ordinary docgen but fails new checked handoff. Compare exact report media,
caption, alt and adjacent branch relationships; record actual mobile preview
and PDF and native DOCX image dimensions with the prior 1x/2x same-placement
witness. Distinguish native format inspection from any viewer rendering and do
not claim Microsoft Word or Google Docs verification from another renderer.
Retain executable and font/environment limitations. The existing CI Python
suite discovers unit tests; the separately documented native qualification
requires its real tools and is not a new hosted dependency or workflow.

Run focused and existing documentation tests, pack validation, whitespace and
full committed project-memory validation against exact current main. Have an
independent reviewer check the final exact diff and native evidence. Publish a
bounded PR only after the coordinator's gate and verify remote ancestry, exact
tree and CI; no merge or deployment by this worker.

## Integration closeout claim

Owner: Byte checked figure delivery worker. Byte may record this status-only closeout following the implementing owner's explicit handoff, with canonical ownership unchanged. Record only the merged bounded implementation from PR #289 as completed in this canonical task record. Preserve every original claim, source snapshot and event. Before changing status, verify the sole complete frontier `50c3ebf0-cb4b-49a9-87e7-92601f4ea045`, exact PR head `7927940f652459831566f50099d3adb87ba1ac30`, merge `42ed4675dde75b0a3ff136a2dfbc911d0c69b2af` as an ancestor of current main, and the completion snapshot's 4 maintained path blobs and modes still matching current main. Require successful exact-head PR and postmerge workflow receipts. This metadata-only claim changes only this task record and its own append-only Project Memory source and events. It does not modify the product, existing tests, ownership of this or other tasks, installation, publication or deployment. It does not close any parent acceptance or confer release authority.

## Integration closeout

[PR #289](https://github.com/spik3r/clanker-foundry/pull/289) merged as `42ed4675dde75b0a3ff136a2dfbc911d0c69b2af`, with exact reviewed head `7927940f652459831566f50099d3adb87ba1ac30`. Original complete event `50c3ebf0-cb4b-49a9-87e7-92601f4ea045` (run `29156a64-5527-45d3-afb6-1907ccf2a06d`, source revision `c212dbd585435fb1f54541c4c8d9057cf33099d9`) is retained, including the earlier scope-parsing failure and the separate genuine requalification run. The merge is an ancestor of main and all 4 completion snapshot path blobs and modes were independently rechecked against current main before closeout. Exact PR-head and merge-push workflow counts were 11/11 and 11/11 successful, respectively (PR: validate 51469050608, project-memory-conformance 51469050343, standalone-skills-install 51469050375; push: validate 51470137951, project-memory-conformance 51470137858, standalone-skills-install 51470137809).

The original completion records the native checked single-figure handoff, same-environment repeated bytes and native four-format export, altered raster/source refusal, independent review and 31 documentation tests. The earlier native browser/DOCX/PDF observations remain separately identified, and portable exact raster bytes, Microsoft Word or Google Docs viewer checks were not qualified. This closeout changes task metadata only with original canonical owner unchanged; no new product verification or release is claimed.
