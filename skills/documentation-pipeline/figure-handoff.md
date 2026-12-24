# Check a generated diagram before using it in a report

Use this local handoff for one diagram in a documentation/v1 report.
[Diagramgen](../../modeling/diagram/README.md) produces the editable source and
checked native SVG. The existing [documentation pipeline](README.md) accepts
a PNG or JPEG figure, but its ordinary validation does not establish that the
image was rendered from the current diagram. The handoff binds the two existing
models and their delivery files. It does not change either model or replace
their review.

## Prepare and check

Use Python 3.10+, the reviewed diagramgen binary (Go 1.27.4 for the current
example), and a locally qualified Inkscape installation. The only raster
recipe is Inkscape page export to PNG at 192 DPI. It accepts neither arbitrary
SVGs nor converter options. Build diagramgen from a reviewed checkout. Record
the exact executable SHA-256s and Inkscape version from a held, trusted local
toolchain; comparing a hash you just took from an unknown download is not
provenance. Keep versions, fonts, libraries and rendering environment
consistent. Executable hashes alone do not pin shared libraries, font
substitution or the entire environment.

From the Foundry root, set the following to the absolute paths and known
identities of your reviewed tools:

- `DIAGRAMGEN` and `DIAGRAMGEN_SHA256`
- `INKSCAPE`, `INKSCAPE_SHA256` and `INKSCAPE_VERSION` (the complete
  `inkscape --version` line)

For the public stock order process, choose a private fresh working directory.
Generate the native bundle before preparing the handoff.

~~~sh
set -eu
: "${DIAGRAMGEN:?Set reviewed diagramgen path}"
: "${DIAGRAMGEN_SHA256:?Set reviewed diagramgen executable SHA-256}"
: "${INKSCAPE:?Set reviewed Inkscape path}"
: "${INKSCAPE_SHA256:?Set reviewed Inkscape executable SHA-256}"
: "${INKSCAPE_VERSION:?Set reviewed Inkscape version}"
work=$(mktemp -d)
source=modeling/diagram/examples/order.json
"$DIAGRAMGEN" validate "$source"
"$DIAGRAMGEN" generate "$source" "$work/native"
"$DIAGRAMGEN" check "$source" "$work/native"
~~~

Create a local `report.json` from the existing documentation model, with
exactly one diagram figure. For the example, save this to
`$work/report-input.json`. The figure's PNG need not exist beside the authoring
model; the handoff creates it beside an unchanged copy of that model.

~~~json
{
  "profileVersion": "documentation/v1",
  "audience": "Order coordinator",
  "readerTasks": ["Choose the action after checking stock."],
  "pages": [{
    "id": "order-handling",
    "title": "Order handling",
    "summary": "Choose the next action after checking warehouse stock.",
    "sections": [{
      "heading": "What happens after the check?",
      "blocks": [{
        "type": "figure",
        "kind": "diagram",
        "path": "figures/order.png",
        "alt": "Order handling process from Sales to Warehouse and back to Sales.",
        "caption": "The yes branch ships an order; the no branch notifies the customer."
      }, {
        "type": "table",
        "columns": ["From", "Condition", "Next step"],
        "rows": [
          ["In stock?", "yes", "Ship order"],
          ["In stock?", "no", "Notify customer"]
        ]
      }]
    }]
  }]
}
~~~

The caption and table are reviewed against the same source model's flows;
the helper does not infer, rewrite or independently attest editorial facts.

~~~sh
helper=skills/documentation-pipeline/scripts/figure_handoff.py
docgen=skills/documentation-pipeline/scripts/docgen.py
figure() {
  python3 "$helper" "$1" \
    --source "$source" --native "$work/native" --report "$work/report-input.json" \
    --diagramgen "$DIAGRAMGEN" --diagramgen-sha256 "$DIAGRAMGEN_SHA256" \
    --inkscape "$INKSCAPE" --inkscape-sha256 "$INKSCAPE_SHA256" \
    --inkscape-version "$INKSCAPE_VERSION" "$2" "$3"
}
figure prepare --out "$work/handoff"
figure check --handoff "$work/handoff"
python3 "$docgen" validate "$work/handoff/report.json"
python3 "$docgen" build "$work/handoff/report.json" \
  --html-diagram-downloads --out "$work/publication"
~~~

The final build needs Pandoc for HTML or Word, and Typst for PDF. The
documentation pipeline uses the verified Pandoc 3.14 and Typst 0.15.1 in CI.
Its usual format selection and native output behavior are unchanged. Open the
Markdown/HTML pages, the editable Word document and the printable PDF, and
review the actual figure, alternative text, caption and decision table.

## What is checked

- `prepare` publishes into a **new directory** after validating the source and
  checking private copies of the complete native bundle. The source model,
  manifest, report and canonical native identity relate to one exact SVG.
  The fixed conversion uses that SVG only. The original report bytes remain
  unchanged in `report.json`; its generated figure is at the report-relative
  path. The versioned `receipt.json` records source, canonical identity,
  manifest and SVG digests, report digest and exact figure locator/metadata,
  recipe, tool identities, PNG bytes/digest, raster dimensions and DPI.
- `check` independently repeats native validation, bundle checking and
  conversion, compares the full directory inventory and exact report, receipt
  and image bytes, and validates the report. It rejects a stale valid PNG even
  if its receipt's PNG digest was edited to match. The receipt is a delivery
  record, not a signature or an authorization to publish.
- Both commands refuse additional figure blocks and non-diagram or non-PNG
  figures rather than silently dropping assets. Model-relative figure paths
  must meet the existing lowercase PNG naming contract. Input leaf symlinks
  and symlinks inside native/handoff directories are refused. Use a real
  existing destination parent, a fresh destination, a pristine native
  bundle, local stable inputs and **no concurrent writers**. Staging cleans up
  after failure, but this is not a race-free transaction or filesystem sandbox.
  Files are limited to 64 MiB; subprocess commands have a two-minute timeout.
- A different tool hash/version, changed source, native bundle, report,
  stale PNG, receipt or extra files stops the check. On drift, inspect the
  source and deliberately prepare a new handoff directory. Do not overwrite
  receipts or generated assets to make old handoffs pass.

## Inspect readability at delivery size

The qualified stock order example's SVG page is 1475 by 420 CSS pixels. Local
Inkscape 1.4, build e7c3feb100, produced 1475 by 420 pixels at 96 DPI and
2950 by 840 at the handoff's 192 DPI; the repeated 192 DPI conversion was
byte-identical in that environment. The latter makes a better inspection
image at zoom, not a guarantee of readable labels at the placed size.

In the review witness, the two rasters had the same placement in the actual
exports: Chromium at 320 CSS pixels viewport placed the image at about
280 CSS pixels wide; Pandoc's native DOCX drawing extent was about
148 by 42 mm (page size and margins implicit), and the A4 Typst PDF image
was about 146.5 by 41.7 mm. Both were one-page delivery examples in a
separate test report. The PDF retained the raster resolutions. Tiny diagram
labels remained tiny at the same physical scale despite higher density.
These are observed examples, not a fixed-width layout promise. Review your
own output at the intended size, including narrow browser and print. A
full-size download is available via the existing HTML option for diagrams;
the adjacent caption and relationship table keep the important choices
readable without zooming. Do not claim Microsoft Word or Google Docs viewer
layout from another renderer.

## Verify changes

Run the focused standard-library tests:

~~~sh
python3 -B -m unittest discover -s skills/documentation-pipeline/tests -p test_figure_handoff.py -v
~~~

The tests isolate external native command boundaries and exercise local
validation, staging, identity, inventory, stale-image and failure behavior.
They do not replace real native qualification. Run the literal native recipe
above with the held tools, then prepare a second fresh directory and compare
it with the first. For a controlled negative, swap just the yes/no labels in
a disposable copy of the source model, generate/check its new native bundle,
and prepare that separately. With the original report unchanged, substituting
the new valid PNG into a copy of the original handoff can satisfy ordinary
docgen validation but must fail the checked handoff against the original
source and bundle, even if its receipt's PNG hash has been recomputed.

Only claim same-environment reproduction and the formats actually inspected.
No automatic publication is performed.
