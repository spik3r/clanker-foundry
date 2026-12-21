# What Foundry can generate

Choose an output below, copy its example model and replace the fictional
content. The examples can be built locally. Use the Go version named by
the relevant generator, and use a fresh output directory when trying a
model. `check` compares a generated bundle with its input.

## Diagrams

| Use this when you need | Start with | Open the result |
| --- | --- | --- |
| Steps and branches | [Basic flowchart](../modeling/diagram/examples/flowchart-basic.json) | [SVG example](../modeling/diagram/examples/generated/flowchart-basic/diagram.svg) |
| Handoffs across teams in a flowchart | [Swimlane](../modeling/diagram/examples/flowchart-swimlane.json) | [SVG example](../modeling/diagram/examples/generated/flowchart-swimlane/diagram.svg) |
| A workflow with named owners | [Workflow](../modeling/diagram/examples/flowchart-workflow.json) | [SVG example](../modeling/diagram/examples/generated/flowchart-workflow/diagram.svg) |
| A program's control flow | [Code flowchart](../modeling/diagram/examples/flowchart-code.json) | [SVG example](../modeling/diagram/examples/generated/flowchart-code/diagram.svg) |
| Process roles, events and gateways | [Order process](../modeling/diagram/examples/order.json) | [SVG](../modeling/diagram/examples/generated/order/diagram.svg) and [BPMN XML](../modeling/diagram/examples/generated/order/diagram.bpmn) |
| Interactions in order | [Checkout sequence](../modeling/diagram/examples/checkout-sequence.json) | [SVG example](../modeling/diagram/examples/generated/checkout-sequence/diagram.svg) |
| Types and their relationships | [Orders class diagram](../modeling/diagram/examples/orders-class.json) | [SVG example](../modeling/diagram/examples/generated/orders-class/diagram.svg) |
| Services, data stores and dependencies | [Architecture model](../templates/diagrams/architecture.json) | Generate `diagram.svg` |

From the Foundry root, generate a flowchart and a process diagram side by side:

```sh
(
  set -eu
  cd modeling/diagram
  preview=$(mktemp -d)
  go build -o "$preview/diagramgen" ./cmd/diagramgen
  for example in flowchart-workflow order; do
    model="examples/$example.json"
    "$preview/diagramgen" validate "$model"
    "$preview/diagramgen" generate "$model" "$preview/$example"
    "$preview/diagramgen" check "$model" "$preview/$example"
  done
  printf 'Diagrams: %s\n' "$preview"
)
```

For exact positioning or linked SVG buttons, see the [editable diagram
starters](../templates/diagrams/README.md), including phase columns, workflow
lanes, a decision matrix and a native BPMN handoff.

## Dashboards and web pages

| Use this when you need | Start with | Output |
| --- | --- | --- |
| A standalone chart dashboard with a fixed dataset | [Operations dashboard](../modeling/diagram/examples/ops-dashboard.json) | [Self-contained HTML](../modeling/diagram/examples/generated/ops-dashboard/dashboard.html) with bar and line charts |
| A component for an existing Solid app | [Operations Solid model](../modeling/diagram/examples/ops-dashboard-solid.json) | [Dashboard.jsx](../modeling/diagram/examples/generated/ops-dashboard-solid/Dashboard.jsx) and [dashboard.css](../modeling/diagram/examples/generated/ops-dashboard-solid/dashboard.css) |
| A fixed research outline for its host app | [Research page model](../modeling/diagram/examples/evidence-atlas-page.json) | [ResearchPage.jsx](../modeling/diagram/examples/generated/evidence-atlas-page/ResearchPage.jsx) and [slots.json](../modeling/diagram/examples/generated/evidence-atlas-page/slots.json) for the app's interactive parts |
| A report that keeps its layout as the period changes | [Two-period remediation example](../modeling/diagram/examples/remediation/README.md) | Bind the new data, then generate and check `dashboard.html` |
| Numeric metrics and tables in a Tesserae page | [Fictional producer fixture](https://github.com/spik3r/tesserae/blob/94afa5f7c70cb8061d5f5761a7a8e296c6c95d5e/test/fixtures/foundry/dashboard-producer-source.json) | Render `tesserae/v1` JSON as HTML or mount it in a React or Solid app |

### Use Foundry with Tesserae

From the Foundry root with Go and Node 22+, set `TESSERAE` to a local
checkout that contains the Foundry fixture. The final output is a standalone
HTML file. [Pin the renderer for repeatable builds](../modeling/diagram/TESSERAE.md).

```sh
(
  set -eu
  : "${TESSERAE:?Set TESSERAE to an absolute path to the Tesserae checkout}"
  preview=$(mktemp -d)
  source="$TESSERAE/test/fixtures/foundry/dashboard-producer-source.json"
  go -C modeling/diagram run ./cmd/diagramgen tesserae "$source" > "$preview/model.json"
  node "$TESSERAE/bin/tesserae.js" "$preview/model.json" > "$preview/dashboard.html"
  printf 'Open %s\n' "$preview/dashboard.html"
)
```

The `tesserae` export covers numeric stats and supported tables. Use the
[opt-in visual views and comparison gallery](../modeling/diagram/TESSERAE.md#dashboard-charts-and-diagram-views)
for bar and line dashboards, flowcharts, BPMN, architecture, class and sequence
diagrams. Each comparison keeps the native Foundry bundle beside the Tesserae
view.

## Documents and reports

| Use this when you need | Start with | Output |
| --- | --- | --- |
| A guide with related pages and figures | [Field Notes](../skills/documentation-pipeline/examples/field-notes.json) | Linked Markdown or HTML pages, or a combined editable Word or printable PDF document |
| A report from reviewed progress or finding data | [Period progress](../modeling/diagram/examples/security-reports/progress.json) or [single finding](../modeling/diagram/examples/security-reports/finding.json) | `report.md`, `report.docx` and `report.pdf` |

To preview the operational guide as linked Markdown from the Foundry root,
use Python 3.10+:

```sh
(
  set -eu
  preview=$(mktemp -d)
  skill=skills/documentation-pipeline
  python3 "$skill/scripts/docgen.py" build "$skill/examples/field-notes.json" \
    --format markdown --out "$preview/guide"
  printf 'Open %s\n' "$preview/guide/markdown/trail-status.md"
)
```

See the [documentation pipeline](../skills/documentation-pipeline/README.md)
for HTML, Word and PDF converter requirements and the [report
walkthrough](../modeling/diagram/SECURITY-REPORT.md) for building and checking
the three report formats using the supplied data.

## Code, lifecycle and terminal tools

| Use this when you need | Start with | Output and walkthrough |
| --- | --- | --- |
| A predicate for a bounded JSON shape | [Validator input](../modeling/jsonvalidator/testdata/sample/model.json) | Go and TypeScript functions. [Run the validator generator](../modeling/jsonvalidator/README.md) |
| A task lifecycle with reviewed transitions | [Task lifecycle model](../modeling/lifecycle/examples/lifecycle.json) | Go reducer, structural tests, SVG, decision table and trace. [Replay the lifecycle](../modeling/lifecycle/README.md#run) |
| A read-only terminal record browser | [Record browser model](../modeling/tui/examples/browser.json) | Go package and a demo using Flexgo and Bubble Tea. [Build and run the demo](../modeling/tui/README.md#try-the-supplied-model) |

## Where presentation belongs

| Responsibility | Owner |
| --- | --- |
| Domain fields, validation, semantic projections, generated artefact identity and offline checks | Foundry or the project that owns the input |
| Shared web components, theme tokens and HTML, React or Solid presentation of a supported view model | [Tesserae](https://github.com/spik3r/tesserae) |
| Application routes, permissions, data loading, state and user actions | The consuming app |
| Portable interchange and standalone artefacts, including SVG, BPMN, Word and PDF | The Foundry generator or the documented converter |
| Terminal widgets and layout | [Flexgo](https://github.com/spik3r/flexgo) |

The [comparison gallery](../modeling/diagram/TESSERAE.md#dashboard-charts-and-diagram-views)
covers the static dashboard and diagram surfaces. Foundry supplies validated
chart data and diagram layout. Tesserae owns their web presentation. Pin them
separately and replay one reviewed input. The generated Solid dashboard and
host-specific research slots have their own consumer contracts. Documents and
review packets carry their own format and evidence requirements. Use the
[publication roadmap](publication-pipeline-roadmap.md) to qualify further
consumer migrations.
