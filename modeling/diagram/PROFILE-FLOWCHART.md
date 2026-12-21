# Flowchart profile v1

`flowchart/v1` draws a flow as a standalone SVG. It is separate
from `process-diagram/v1`: it does not emit BPMN XML or claim BPMN semantics.
The model describes a graph; it does not choose a response, run code or approve
an action.

## Chart types

- `basic` — a short process with actions and decisions.
- `swimlane` — the same flow grouped by role or team. Lanes appear in the order
  listed in the model; every node names one lane.
- `workflow` — task ownership and review steps. A process node can include an
  `owner` label beneath its action.
- `code` — control flow with input/output, predefined-process and connector
  symbols. Back edges can show loops.

The chart type guides which extra fields and symbols are valid. All chart types
use the same nodes and directed flows.

## Symbols

| Kind | Symbol | Use |
| --- | --- | --- |
| `start`, `end` | Oval | Entry and exit |
| `process` | Rectangle | An action or step |
| `decision` | Diamond | A question with two or more labelled outcomes |
| `input`, `output` | Parallelogram | Data entering or leaving a process |
| `document` | Document | A document used or produced |
| `data` | Cylinder | Stored data |
| `predefined` | Double-sided rectangle | A named routine or subprocess in code |
| `connector` | Circle | A named code-flow connection point |

Use short labels on decision branches, such as `Yes` and `No`. A dotted flow
marks an uncertain or proposed path; it does not mean that the generator has
evaluated that path.

## Theme

Set `theme` to `plain` for black-and-white symbols or `themed` for Foundry's
accessible light palette. A themed model can override any color with a
six-digit hex value under `palette`. The validator checks minimum text and
symbol contrast. Palette values are plain data; SVG markup and arbitrary CSS
are not accepted.

## Model rules

- The model has one start, at least one end, 2–64 nodes and 1–128 flows.
- Every node must be reachable from the start and lead to an end. Cycles are
  allowed for retry and loop paths.
- A decision has at least two outgoing flows. Label each branch.
- Other actions have one outgoing flow; actions can have multiple incoming
  flows to represent a merge or loop.
- `swimlane` requires 1–8 lanes and a valid lane on each node. Other chart types
  do not accept lanes. `owner` is available only for `workflow` process nodes.
- Labels are plain text. Decisions allow 56 characters, start and end
  labels allow 32, and code connectors allow four. Other nodes allow 60
  characters, or 40 in workflows. Lane labels allow 48 characters and
  flow labels allow 12.
- Layout is automatic. Basic, swimlane and workflow charts read left to right.
  Code charts read top to bottom. Connectors use horizontal and vertical runs
  with rounded bends, and outcome labels sit beside their branches. The profile
  uses model order for lanes and keeps return paths clear of node boxes.
- The model has no manual coordinates, custom routing, nested subprocesses,
  clickable links, data-flow semantics or executable code.

Go validation is authoritative. The JSON Schema is an authoring aid.

## Run it

```sh
cd modeling/diagram
go run ./cmd/diagramgen validate examples/flowchart-basic.json
go run ./cmd/diagramgen generate examples/flowchart-basic.json /tmp/flowchart-basic
go run ./cmd/diagramgen check examples/flowchart-basic.json /tmp/flowchart-basic
```

Examples cover [basic](examples/flowchart-basic.json),
[swimlane](examples/flowchart-swimlane.json),
[workflow](examples/flowchart-workflow.json) and
[code](examples/flowchart-code.json) charts.

The symbol guide follows common conventions described by Figma's
[flowchart guide](https://www.figma.com/resource-library/how-to-create-a-flow-chart/)
and [flowchart types reference](https://www.figma.com/resource-library/types-of-flow-charts/).
