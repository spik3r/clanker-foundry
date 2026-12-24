# Check a chart figure against its source

Use the existing [dashboard model](../../modeling/diagram/DASHBOARD.md)
and [Tesserae presentation](../../modeling/diagram/TESSERAE.md) to produce
one checked chart image for an existing [documentation model](README.md).
The chart stays a projection of the numerical source. Keep the chart's
exact values as an editable table immediately after its figure in the
same report section.

This command prepares one bar or line chart from a checked HTML dashboard bundle.
It accepts one widget, one dataset, one to seven short distinct bar categories
(or two to seven line categories),
one or two short distinct series labels, with no collapsed internal
whitespace, and whole counts from 0 to
999999. Every category label must be shown exactly in the browser plot.
It refuses abbreviated, ordinal or omitted category labels, one-point line charts,
additional figures, unrelated media and nonmatching table values instead
of changing the model. The report author supplies the alt and caption.
The table must have the source category column label and ordered series
labels, with the same ordered rows and decimal strings as the checked
source. The chart may not make tiny positive counts visible at a
large scale; the adjacent exact table remains necessary. A line axis can
start above zero and show fractional tick labels even for integer counts.
State the nonzero scale in the caption or alt where it affects interpretation: a
one-unit move can fill a tightly scaled plot. All-zero or coincident series
can overlap and tiny changes can be subpixel. The supplied category order
is equally spaced, not an elapsed-time scale. Use complete, comparable
periods or disclose irregular or missing periods; do not invent zero values
or imply continuity. Prefer the native table or a suitable time-axis chart
when elapsed time matters. A line connects observations; it does not
establish intermediate measured values or causation.

## Use reviewed tools

The qualified example used Go 1.27.4, Node v24.24.0, Chromium for
Testing headless shell 159.0.8154.6 and Python 3.12.16 with Playwright
1.62.0. The renderer snapshot was Tesserae
[dc213003c107b24dafc8ceeb6e621f9a80ab7090](https://github.com/spik3r/tesserae/tree/dc213003c107b24dafc8ceeb6e621f9a80ab7090).
Supply a clean locally available, independently reviewed exact Tesserae
checkout and the verified executable identities for your environment.
The script does not install tools, fetch updates or use your browser
profile. Use the held, trusted toolchain; do not pass an unreviewed
executable or revision as an expected identity. Requalify a new version
before using it. Unset inherited Node and Playwright overrides in the
isolated test shell. Use a local disposable workspace with stable inputs
and destination directories and no concurrent writers.

From the Foundry root with the qualified Go toolchain on PATH, prepare
an example from the fictional operations fixture. The following block
makes a one-widget projection in a new disposable directory and an
authored report containing its native exact table; it does not modify
the checked-in model.

~~~bash
set -euo pipefail
umask 077
export GOENV=off GOFLAGS= GOWORK=off GOTOOLCHAIN=local
foundry="$(pwd -P)"
work="$(mktemp -d)"
go -C "$foundry/modeling/diagram" build -mod=readonly \
  -o "$work/diagramgen" ./cmd/diagramgen
python3 - "$foundry" "$work" <<'PY'
import json, sys
from pathlib import Path
foundry, work = map(Path, sys.argv[1:])
model = json.loads((foundry / "modeling/diagram/examples/ops-dashboard.json").read_text())
model["widgets"] = [w for w in model["widgets"] if w["id"] == "ByDay"]
model["layout"] = [["ByDay"]]
(work / "source.json").write_text(json.dumps(model, indent=2) + "\n")
dataset = model["datasets"][0]
report = {
    "profileVersion": "documentation/v1",
    "audience": "Fictional operations coordinators",
    "readerTasks": ["Compare daily orders placed and shipped."],
    "pages": [{
        "id": "weekly-operations",
        "title": "Weekly operations",
        "summary": "Fictional comparison of placed and shipped orders in week 45.",
        "sections": [{
            "heading": "Orders by day",
            "blocks": [
                {"type": "figure", "kind": "chart", "path": "orders.png",
                 "alt": "Grouped bars comparing placed and shipped orders by day. Exact values follow.",
                 "caption": "Orders placed and shipped per day, week 45 (fictional)."},
                {"type": "table", "columns": [c["label"] for c in dataset["columns"]],
                 "rows": [[str(v) for v in r] for r in dataset["rows"]]},
            ],
        }],
    }],
}
(work / "report.json").write_text(json.dumps(report, indent=2) + "\n")
PY
"$work/diagramgen" validate "$work/source.json"
"$work/diagramgen" generate "$work/source.json" "$work/native"
"$work/diagramgen" check "$work/source.json" "$work/native"
printf 'Example source and report: %s\n' "$work"
~~~

In the same shell, set `TESSERAE` to the reviewed exact local checkout,
`NODE` and `CHROMIUM` to the verified absolute executable paths, and
`DIAGRAMGEN_SHA256`, `NODE_SHA256` and `CHROMIUM_SHA256` to the
independently verified SHA-256 values as shell-local Bash variables. The
capture refuses any inherited `NODE_` or `PLAYWRIGHT_` environment
overrides, including an exported `NODE_SHA256`. The command below removes
the export attribute from that hash without changing its value. Unset any
other inherited overrides in this disposable shell. A newly built diagramgen binary
may have different bytes from another build; verify the one held from
the reviewed checkout rather than reuse another machine's hash.
The command checks the supplied identity, not whether it was approved.

~~~bash
: "${TESSERAE:?Set the reviewed checkout}"
: "${NODE:?Set the verified Node executable}"
: "${CHROMIUM:?Set the verified Chromium executable}"
: "${DIAGRAMGEN_SHA256:?Set verified generator hash}"
: "${NODE_SHA256:?Set verified Node hash}"
export -n NODE_SHA256
: "${CHROMIUM_SHA256:?Set verified Chromium hash}"
unset NODE_OPTIONS NODE_PATH NODE_EXTRA_CA_CERTS NODE_USE_ENV_PROXY
unset PLAYWRIGHT_NODEJS_PATH PLAYWRIGHT_DRIVER_PATH PLAYWRIGHT_BROWSERS_PATH
args=(
  --source "$work/source.json"
  --native "$work/native"
  --report "$work/report.json"
  --diagramgen "$work/diagramgen"
  --diagramgen-sha256 "$DIAGRAMGEN_SHA256"
  --tesserae "$TESSERAE"
  --tesserae-revision dc213003c107b24dafc8ceeb6e621f9a80ab7090
  --node "$NODE" --node-version v24.24.0 --node-sha256 "$NODE_SHA256"
  --chromium "$CHROMIUM" --chromium-version 159.0.8154.6
  --chromium-sha256 "$CHROMIUM_SHA256" --playwright-version 1.62.0
)
script="$foundry/skills/documentation-pipeline/scripts/chart_handoff.py"
python3 -B "$script" prepare "${args[@]}" --out "$work/handoff"
python3 -B "$script" check "${args[@]}" --handoff "$work/handoff"
python3 -B "$foundry/skills/documentation-pipeline/scripts/docgen.py" build \
  "$work/handoff/report.json" --out "$work/report-output"
~~~

The stock example above remains a bar chart. For a line chart, use a separately
reviewed model containing one supported `line` widget and its matching
figure, alt, caption and exact native table. Use the same validate, generate,
check and handoff commands against those reviewed inputs, in a new destination;
do not relabel a bar receipt or substitute a screenshot.

The selected bar chart contains seven pairs of bars: Monday 120 placed and
96 shipped, Tuesday 135 placed and 130 shipped. Compare all seven rows
with the native table. Open the Markdown, standalone HTML, Word and PDF
outputs that you requested. For documentation export, Markdown needs only Python. HTML and Word
require Pandoc; PDF additionally requires Typst. The example was
qualified with Pandoc 3.14 and Typst 0.15.1.

## What is checked

The command checks the original native HTML/model/manifest against the
source with diagramgen, projects a fresh view, and renders that view via
a private archive of the exact reviewed Tesserae source, verifying every
regular tracked file path, Git blob and executable mode against the pinned
commit. An omitted or attribute-substituted archive file is refused. It checks
the actual chart title, categories and visible text bounds, series, mark positions, observed axis and exact values table in a fresh browser context. It captures the title,
plot and legend with a fixed print layout, not the duplicate browser
table. The report keeps its own native editable table.

The private browser uses no signed-in profile and only the model-derived
local HTML, with offline context and unexpected-route refusal. The
qualification used the isolated cloud headless browser with
`--no-sandbox`; this is **not** an OS or network sandbox. Use only the
approved local source and trusted pinned executable/package environment.
For line charts, the check also matches ordered polyline and point positions to
source values using the observed numeric ticks, verifies the zero axis only
when present in the scale, and checks the plotted strokes against their legend
swatch or samples. Decorative legend SVGs are not data plots.
The bar receipt remains `foundry-chart-handoff/v1`; a line uses
`foundry-chart-line-handoff/v1` and additionally records its observed tick,
zero-axis and series style facts. These versions are not interchangeable.
The receipt binds the source, native manifest, view and rendered HTML
digests, tool identities, capture clip, pixel dimensions, report bytes,
figure/table metadata and PNG. It does not bind every OS library or
font or authorize publication. Byte comparisons are same-environment
checks, not cross-platform exact-byte assurances.

Preparation uses a new destination, refuses occupied paths or symlinks,
and publishes only the fresh staged report, relative PNG and receipt
after validation. Check repeats the capture in private scratch and
compares unchanged report, image and receipt bytes and inventory;
it does not overwrite or repair anything. Staging assumes stable
directories with no concurrent writers, not a race-free transaction.

A valid alternative PNG can pass ordinary docgen. In a disposable
copy, swap Monday and Tuesday shipped counts (leaving the sum
unchanged), regenerate the altered native dashboard and chart from that
source with its corresponding altered table, and substitute that PNG
at the original handoff path. The checked original must refuse even
if the substituted image hash in the receipt is updated.
Never edit an existing receipt to conceal drift; prepare anew
from reviewed inputs when facts change.

## Review at the actual delivery size

The print-crop example produces a 2040 by 962 pixel image. Its
placement in an A4 Typst PDF was approximately 146.5 by 69.1 mm;
the native Word drawing recorded about 148.2 by 69.9 mm. At a
320 CSS pixel browser viewport the figure occupied about 280 by
132 CSS pixels. The raster is useful as an overview but small axis
and legend text is not guaranteed independently readable on a phone.
The adjacent native table and caption remain legible. Review the
full-size chart using the [existing Tesserae browser view](../../modeling/diagram/TESSERAE.md#dashboard-charts-and-diagram-views)
when details matter. No direct Microsoft Word or Google Docs viewer
qualification or universal accessibility claim is made.

Unit checks isolate local validation, safety and comparison logic.
Run them with the existing documentation suite:

~~~sh
python3 -B -m unittest discover -s skills/documentation-pipeline/tests -p test_chart_handoff.py -v
~~~

The native qualification requires the real tools and model replay
above; unit test success alone does not establish browser or document
rendering. No automatic publication occurs.
