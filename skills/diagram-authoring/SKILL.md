---
name: diagram-authoring
description: Create or refine flowcharts, phased workflows, routing overviews and decision matrices with Clanker Foundry. Use when a process diagram needs precise layout, clear branches, resource links or publication as SVG and PNG.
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
- Copy the decision matrix SVG when two inputs determine an outcome. Set out
  both criteria before the lookup and show who acts or what happens next.

## Refine the diagram

Use short verb-led tasks and decision questions. Combine consecutive tasks
when the same role does both and no decision or handoff sits between them.
When ownership matters, use lanes, short role badges or subtle fills with a
labelled legend. Keep long procedures, contact lists and approval lookups in
linked references or sections below the diagram.

Use horizontal and vertical connectors with rounded bends. Give arrows clear
ports and put branch labels beside their own segments. Leave extra space where
labels wrap, especially between criteria rows. Use soft tints and explicit
labels so levels and roles are legible without colour. Read every route at the
intended viewing size and check that turns, labels and arrowheads have room.

## Deliver

Follow the [export and linking guidance](../../templates/diagrams/README.md#export-and-links).
Check the editable SVG and any PNG at the size and in the viewer the reader
will use. Verify each real link in its intended destination. Save beside the
existing diagram with a distinct name when the user wants a comparison.
