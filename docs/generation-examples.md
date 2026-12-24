# What Foundry can generate

Choose an output below, copy its example model and replace the fictional
content. The examples can be built locally. Use the Go version named by
the relevant generator, and use a fresh output directory when trying a
model. For Go model generators that support `check`, it compares a
generated bundle with its input.

Working with a coding agent? The [selected-skills installation guide](standalone-skills.md)
shows how to link only the skills you need into Codex or Claude Code,
without the full pack. Open a fresh client session if needed and choose
the skill for the output below. Keep the reviewed Foundry checkout.

## Diagrams

Use the [diagram-authoring skill](../skills/diagram-authoring/SKILL.md)
when the graph describes relationships, decisions or handoffs rather than
numeric values. Follow the model and output format for the selected starter.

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

Use the [dashboard-authoring skill](../skills/dashboard-authoring/SKILL.md)
for numerical charts, metrics and recurring dashboards with supplied data.
Use its reviewed data route rather than inventing values or substituting
unsupported chart types.

Use Tesserae to present supported Foundry dashboards and diagrams in a browser.
The native Foundry outputs are available from the same source for comparison
and for handoff as standalone HTML, SVG or BPMN.

| Use this when you need | Start with | Output |
| --- | --- | --- |
| A standalone chart dashboard with a fixed dataset | [Operations dashboard](../modeling/diagram/examples/ops-dashboard.json) | [Self-contained HTML](../modeling/diagram/examples/generated/ops-dashboard/dashboard.html) with bar and line charts |
| A component for an existing Solid app | [Operations Solid model](../modeling/diagram/examples/ops-dashboard-solid.json) | [Dashboard.jsx](../modeling/diagram/examples/generated/ops-dashboard-solid/Dashboard.jsx) and [dashboard.css](../modeling/diagram/examples/generated/ops-dashboard-solid/dashboard.css) |
| A fixed research outline for its host app | [Research page model](../modeling/diagram/examples/evidence-atlas-page.json) | [ResearchPage.jsx](../modeling/diagram/examples/generated/evidence-atlas-page/ResearchPage.jsx) and [slots.json](../modeling/diagram/examples/generated/evidence-atlas-page/slots.json) for the app's interactive parts |
| A report that keeps its layout as the period changes | [Two-period remediation example](../modeling/diagram/examples/remediation/README.md) | Bind the new data, then generate and check `dashboard.html` |
| Numeric metrics and tables in a Tesserae page | [Fictional producer fixture](https://github.com/spik3r/tesserae/blob/94afa5f7c70cb8061d5f5761a7a8e296c6c95d5e/test/fixtures/foundry/dashboard-producer-source.json) | Render `tesserae/v1` JSON as HTML or mount it in a React or Solid app |

### Use Foundry with Tesserae

For a new chart dashboard or a browser diagram preview, export with
`diagramgen tesserae-view`. Open the
[comparison gallery](../modeling/diagram/TESSERAE.md#dashboard-charts-and-diagram-views)
to compare both outputs. The dashboard pages let you switch between **Tesserae
dark** and **Foundry palette**. Add `--theme foundry` when creating the gallery
to open it in that palette. Diagram colours come from the diagram model.

The [single-model walkthrough](../modeling/diagram/TESSERAE.md#render-your-own-model)
shows both exports and the theme settings for standalone HTML. Use
`diagramgen tesserae` when an existing metric-and-table consumer expects
`tesserae/v1`. See the [compatibility fixture](../modeling/diagram/TESSERAE.md#preview-the-fixture-node-only).

## Documents and reports

Use the [documentation-pipeline skill](../skills/documentation-pipeline/SKILL.md)
for practical reference pages, procedures and guides. It uses Python docgen,
not the Go diagram generator. For a PNG of one checked native diagram, use the
[checked diagram figure handoff](../skills/documentation-pipeline/figure-handoff.md)
before exporting the document. For one supported checked bar or line chart with its
native exact-value table, use the
[checked chart handoff](../skills/documentation-pipeline/chart-handoff.md).

Use the [security-report-writer skill](../skills/security-report-writer/SKILL.md)
for documenting supplied, reviewed security findings or remediation progress.
Choose a reviewed report model for deterministic generation or the editable
templates for drafting from existing notes; these are different routes.
Neither reviews the underlying evidence for you or submits the report.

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
