---
name: diagram-authoring
description: Create or refine flowcharts, phased workflows, routing overviews and decision matrices with Clanker Foundry. Use when a process diagram needs precise layout, clear branches, resource links or delivery as a Tesserae browser view, SVG or PNG.
---

# Diagram authoring

Start with the supplied flow or process source. Identify the decisions, branch
conditions, handoffs and outcomes the reader needs. Carry over the source's
approval gates and stop paths. Mark missing decisions or links for confirmation.

## Choose a starter

Resolve this file's real path if the skill is installed as a symlink. The
[diagram starter index](../../templates/diagrams/README.md) is in the Foundry
checkout. A standalone installation can use a separate Foundry checkout.

- Use a JSON model for reproducible flowchart, swimlane, code flowchart or BPMN
  output. Use the profile's plain or themed palette as requested. Run
  `validate`, `generate` and `check` from the index.
- Copy the editable routing SVG for shared intake that splits into parallel
  paths. Give each branch a clear outcome and label conditions on the lines.
- Copy the phased workflow SVG for a process that reads across columns. Stack
  the work within each phase and route handoffs through the gutters.
- Copy the workflow lanes SVG to compare complete routes. Give each route a
  row and align the action, evidence and outcome so they can be read across.
- Copy the decision matrix SVG when two inputs determine an outcome. Set out
  both criteria before the lookup and show who acts or what happens next.
- Use the native BPMN handoff starter when the process needs to show who
  acts, where control changes hands and which decisions lead to each outcome.
  Put people and systems in their own lanes and annotate future behaviour.

## Refine the diagram

Use short verb-led tasks and decision questions. Combine consecutive tasks
when the same role does both and no decision or handoff sits between them.
Keep the required actions in order within the combined box. Put conditions
on their decision branches and keep distinct outcomes visible.

Name automatic steps and the outcome they produce. Show the handoff when
one role checks the result and another updates the record. Use a labelled
note for optional or future automation and state when it applies.

When ownership matters, use lanes or short role labels. Keep long procedures,
options and approval lookups in linked references or sections below the diagram.

Use horizontal and vertical connectors with rounded bends. Give arrows clear
ports and put branch labels beside their own segments. Leave extra space where
labels wrap, especially between criteria rows. Use soft tints and explicit
labels so levels and roles are legible without colour. Read every route at the
intended viewing size and check that turns, labels and arrowheads have room.

## Deliver

For browser delivery from a supported JSON model, export with
`diagramgen tesserae-view MODEL` and render the exported JSON with Tesserae.
Keep the checked native Foundry output beside the Tesserae view for
comparison. The [web presentation guide](../../modeling/diagram/TESSERAE.md#dashboard-charts-and-diagram-views)
shows both commands, the gallery and the theme choices. Dashboard previews
can use Tesserae dark (`--theme slate`) or the Foundry palette
(`--theme foundry`) in the gallery. Diagrams use the authored plain or themed
palette in either renderer.

For portable or linked diagrams, generate the native SVG and any requested
PNG or BPMN file. Follow the [export and linking guidance](../../templates/diagrams/README.md#export-and-links).
Check the editable SVG and any PNG at the size and in the viewer the reader
will use. Verify each real link in its intended destination. Save beside the
existing diagram with a distinct name when the user wants a comparison.
For BPMN, check that the editable file and image represent the same tasks,
branches and annotations.
