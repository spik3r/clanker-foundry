# Present Foundry models with Tesserae

Use Tesserae for supported web views of Foundry models. Start with
[dashboard charts and diagram views](#dashboard-charts-and-diagram-views)
for new browser previews or a side-by-side comparison with a native bundle.

## Metrics and tables compatibility export

`diagramgen tesserae MODEL` validates a `dashboard/v1` model and writes a
`tesserae/v1` presentation model to stdout. It does not render HTML, fetch or
install Tesserae, write files, or alter the existing dashboard generator output.

This experimental seam originally targeted Tesserae `c2ae9ec`; it is not a
released package integration. The consumer owns themes, markup and final rendering limits.
The external renderer must still validate the emitted model and enforce its
1 MiB HTML output limit. Source size acceptance does not guarantee rendered size.

Supported mapping:

- Numeric stat values become metrics. Values must be unformatted decimal text
  accepted by the dashboard fixed-point number contract; `42%`, `unknown`, units,
  exponent notation and missing-state inference are refused, not guessed.
- Table selected columns and rows retain order. Number cells become canonical
  display strings, avoiding numeric round trips. At most eight selected columns
  are accepted, even though Foundry can describe twelve.
- Widget reading order follows layout, not the normalized widget array. Grid-row
  groupings are **not retained**: Tesserae owns responsive layout.
- Charts and other unsupported widgets cause whole-export refusal. Nothing is
  silently omitted. Empty tables retain `rows: []`.

Output is deterministic compact JSON with one newline, bounded to 512 KiB.
It carries plain text, not trusted HTML; consumers must escape it. Numeric metric
JSON remains canonical decimal, but Tesserae's JavaScript renderer subsequently
uses Number and its display formatting. This is not arbitrary-precision rendering.
Theme/density/mode use Tesserae defaults; there is no duplicated theme catalogue
in Foundry. React, Solid and Jekyll integrations are not implemented here.

For a live export from your checkout, follow the [two-repository
example](../../docs/generation-examples.md#use-foundry-with-tesserae).
The [presentation boundary](../../docs/generation-examples.md#where-presentation-belongs)
covers native artefacts and consuming apps.

## Preview the fixture (Node only)

From the root of a clean
[Tesserae checkout at `cf41f792`](https://github.com/spik3r/tesserae/tree/cf41f792b7c7ec1c78091906541f5d1700c0b27d),
with Node 22 or newer:

```sh
(
  work=$(mktemp -d) || exit 1
  node bin/tesserae.js test/fixtures/foundry/dashboard-producer-export.json > "$work/dashboard.html" &&
    printf 'Open %s\n' "$work/dashboard.html"
)
```

Open the printed path. Records comes first, with Weight before Item and the
`1.25` row before `0`; Ratio and Count follow. This renders a **recorded
Foundry export**. It does not run Foundry or prove what another version exports.

## Verify a fresh export (Go and Node)

Use Tesserae's [pinned producer replay](https://github.com/spik3r/tesserae/blob/cf41f792b7c7ec1c78091906541f5d1700c0b27d/test/fixtures/foundry/README.md#replay-the-pinned-producer).
It starts from the same checked-in dashboard source, runs Foundry
`ea6aa1e3` with Go 1.27.3, compares the new JSON byte-for-byte with the
recorded export, then renders the new export and runs the consumer tests.
A mismatch stops the replay before rendering; investigate it rather than
overwriting the recorded fixture.

The existing dashboard bar/line examples are deliberately not portable through
this seam. The fixture tests define the accepted narrow contract.

## Dashboard charts and diagram views

Use `diagramgen tesserae-view MODEL` for a Tesserae browser view.
It exports the `tesserae/view/v1` model for numeric and formatted stats,
bar and line charts, tables of up to 200 rows and 12 columns, and dashboard
row groups. Tesserae caps rendered HTML at 1 MiB, including escaped table text. Flowcharts, BPMN,
architecture, UML class and UML sequence views carry the diagram's layout,
labels and authored colours. Use `diagramgen generate` for the native
dashboard HTML, SVG, BPMN XML and generator manifests.

### Compare both renderers

Run from the Foundry root with its required Go version and Node 22+.
Set `TESSERAE` to your checkout of Tesserae. The examples use
[Tesserae `86ee6ac`](https://github.com/spik3r/tesserae/tree/86ee6ac3a60e370b0ee5d0ede12eb4de8a72a572).
Use a fresh gallery output directory. For ready-to-open dashboard and diagram
examples, see the [Tesserae recipe gallery](https://github.com/spik3r/tesserae/blob/86ee6ac3a60e370b0ee5d0ede12eb4de8a72a572/docs/visual-views.md#recipe-gallery).

```sh
(
  set -eu
  : "${TESSERAE:?Set TESSERAE to the absolute path to a Tesserae checkout}"
  preview=$(mktemp -d)
  node "$TESSERAE/scripts/compare-foundry-views.js" --theme slate "$PWD" "$preview/comparisons"
)
```

Open the printed index. Both panes use the same public example model. The
gallery keeps each checked native bundle in a `foundry/` folder and gives
you the full SVGs for diagram examples. BPMN cases also link to the native
BPMN file.

Dashboard comparisons open in **Tesserae dark**. Choose **Foundry palette**
in the page to match the native dashboard colours in the browser's light or
dark mode. Pass `--theme foundry` to the gallery command to select it on
open. `--theme slate` selects Tesserae dark on open. Each build offers both
choices. The controls apply to dashboards. Diagram colours follow the
Foundry model's plain or themed palette.

### Render your own model

From the Foundry root, set `TESSERAE` as above and replace the source path
with your model when ready. The native and Tesserae outputs go in the same
temporary folder.

```sh
(
  set -eu
  : "${TESSERAE:?Set TESSERAE to the absolute path to a Tesserae checkout}"
  preview=$(mktemp -d)
  go -C modeling/diagram build -o "$preview/diagramgen" ./cmd/diagramgen
  model=modeling/diagram/examples/ops-dashboard.json
  "$preview/diagramgen" generate "$model" "$preview/foundry"
  "$preview/diagramgen" check "$model" "$preview/foundry"
  "$preview/diagramgen" tesserae-view "$model" > "$preview/view.json"
  node "$TESSERAE/bin/tesserae.js" "$preview/view.json" > "$preview/tesserae.html"
  printf 'Open %s and %s\n' "$preview/foundry/dashboard.html" "$preview/tesserae.html"
)
```

To choose a palette for standalone HTML, add the following top-level fields
to `view.json` and rerun the Tesserae render command. Choose a separate output
filename if you want both palettes saved.

| Look | Fields in `tesserae/view/v1` JSON |
| --- | --- |
| Tesserae dark | `"theme": "slate", "mode": "dark"` |
| Foundry palette, follows the browser | `"theme": "foundry", "mode": "auto"` |
| Foundry palette, fixed light or dark | `"theme": "foundry"` with `"mode": "light"` or `"mode": "dark"` |

For a flowchart or BPMN model, open the resulting `foundry/diagram.svg`
beside the Tesserae HTML. Edit diagram shape colours and geometry in the
Foundry model. For linkable SVGs and PNG delivery, use the
[diagram starter library](../../templates/diagrams/README.md#export-and-links).
