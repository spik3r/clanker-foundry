# Tesserae export seam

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

Use `diagramgen tesserae-view MODEL` for the opt-in `tesserae/view/v1` path.
It exports formatted and numeric stats, bar and line chart series, tables
with up to twelve columns, and dashboard row groupings. For flowchart,
process, architecture, class and sequence profiles, Foundry projects its
diagram geometry, labels and styles as data. Tesserae renders the view in a
browser-ready page. The native dashboard, SVG, BPMN XML and generator
manifests remain available through `diagramgen generate`.

From a Tesserae checkout with the view renderer, run its comparison command
with Node 22+ and the Go version used by Foundry:

```sh
FOUNDRY=/absolute/path/to/clanker-foundry
preview=$(mktemp -d)
node scripts/compare-foundry-views.js "$FOUNDRY" "$preview/comparisons"
```

Open the printed index to compare bar and line charts, the four flowchart
forms, BPMN, architecture, sequence and class. The script generates each
native bundle, builds the Tesserae view from the same model and checks the
native output afterward. The assembled HTML uses separate static panes for
each view. The metrics-only export above remains a separate compatibility
path for older consumers.
