# Diagram starters

Use the [diagram authoring skill](../../skills/diagram-authoring/README.md) to
choose a layout, refine the flow and check the result at its publication size.

## Deterministic models

Copy a JSON starter into your project. Edit the model, not the generated
picture. The templates cover common structural and process diagrams.

| Start with | Use it to show | Output |
| --- | --- | --- |
| [UML class](uml-class.json) | types, interfaces, members and dependencies | SVG |
| [UML sequence](uml-sequence.json) | who sends what, in what order | SVG |
| [BPMN process](bpmn-process.json) | work ownership, branches and outcomes | SVG and BPMN 2.0 XML |
| [Logical architecture](architecture.json) | actors, services, data stores and external dependencies | SVG |
| [Basic flowchart](flowchart-basic.json) | steps and decisions in a simple process | SVG |
| [Swimlane flowchart](flowchart-swimlane.json) | handoffs across roles or teams | SVG |
| [Workflow diagram](flowchart-workflow.json) | owned review steps and outcomes | SVG |
| [Code flowchart](flowchart-code.json) | code paths, routines, connectors and loops | SVG |

From a Foundry checkout with the Go version specified by the
[diagram generator](../../modeling/diagram/README.md):

```sh
cd modeling/diagram
model=../../templates/diagrams/architecture.json
out="$(mktemp -d)/diagram"
go run ./cmd/diagramgen validate "$model"
go run ./cmd/diagramgen generate "$model" "$out"
go run ./cmd/diagramgen check "$model" "$out"
```

1. Give each item a stable ID. Update references when an item is renamed.
2. Keep the scope narrow: one type slice, interaction, process or system view.
   Sequence steps/participants, BPMN lanes and architecture nodes keep their
   authored order. Architecture links sort by ID.
3. Review the JSON for meaning and direction. Replace placeholder details with
   confirmed facts. Have the generator validate it, then open the SVG.
   For architecture revisions, also [compare the source models](../../modeling/diagram/README.md#compare-architecture-versions).
   The SVG can shorten a label. When a node or link keeps its ID, the comparison
   shows the full old and new values of a changed label, even if the pictures look the same.
4. Keep the source model and, if you commit the output, commit the entire bundle.
   The canonical model and hash manifest are always generated. Run `check` in
   CI to catch hand edits or missing output; regenerate into a fresh directory
   after a reviewed change.

These are bounded profiles, not formal UML or C4 editors, a deployment map, or
an executable BPMN engine. Flowchart models use the
[flowchart profile](../../modeling/diagram/PROFILE-FLOWCHART.md); they are
separate from BPMN-style process diagrams. See the
[profile limits](../../modeling/diagram/README.md) before extending a model.

## Editable SVG layouts

Copy an SVG and edit its labels, steps and connectors in a vector editor or
directly in the SVG. These layouts use editable text and have no font, image or
script dependencies. Use the sample content for layout only.

| Start with | Use it to show |
| --- | --- |
| [Routing overview](routing-overview.svg) | Shared intake, two labelled paths and a compact guide link |
| [Phased workflow](workflow-phases.svg) | Steps running down phase columns, with handoffs across gutters and a return loop |
| [Decision matrix](decision-matrix.svg) | Separate inputs, a lookup grid and the next owner or action |
| [Workflow lanes](workflow-lanes.svg) | Alternative routes aligned by action, check and outcome, with a labelled future pilot |
| [BPMN handoff preview](bpmn-handoff.svg) | The same request process with team and system lanes, a decision and a future pilot note |

The examples use soft fills. For a plain version, use white fills and slate
strokes. Keep the shapes, text labels and line contrast so the flow still reads
in monochrome. Update the SVG title and description when adapting a template.

## Editable BPMN handoff

Copy [bpmn-handoff.bpmn](bpmn-handoff.bpmn) into a BPMN editor to change the
tasks, role lanes, decision branches or attached note. It represents a
process for review. Export a fresh preview after an edit so that the BPMN
and image show the same layout and paths. The native file and its SVG
preview are standalone examples outside a deterministic generator bundle.

## Export and links

- Keep the editable SVG as the source. Export the finished diagram to PNG from
  a vector editor, or use `rsvg-convert --zoom 2 diagram.svg --output diagram.png`
  if installed. Check both at the intended display size.
- For a standalone SVG, adapt the routing starter's guide shortcut. Replace
  the example URL with a verified HTTPS destination and update the visible
  label and accessible name. Keep the transparent link area aligned to the
  visible button. Open the SVG directly in a browser and test the button.
- In Confluence or another page that displays the SVG as an image, include
  ordinary page links near the diagram. Use the same approach with PNG. Put
  essential links there even if the standalone SVG also links to them.
- Keep linked SVGs outside deterministic generator bundles. Generated SVGs
  are inert and the generator's `check` command verifies their exact output.
