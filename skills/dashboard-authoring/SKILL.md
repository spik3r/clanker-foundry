---
name: dashboard-authoring
description: Create or update a reproducible chart, dashboard or recurring numerical report from supplied data with Clanker Foundry. Use for bar and line charts, metrics and tables with static HTML, Solid or Tesserae presentation. Not for relationship diagrams, live analytics or unsupported chart types.
---

# Dashboard authoring

Identify the reader, decision, reporting period, units, desired comparisons and
delivery format. Use only supplied facts or approved source material. Keep the
reviewed source, derived model and generated output distinct. A chart that
renders successfully can still misrepresent its data.

## Choose a supported route

Resolve the real path of this SKILL.md if it is linked into a client. Follow the
references in that Foundry checkout, not paths relative to a client's skill
directory. A copied standalone skill requires a separate trusted Foundry
checkout. Record its reviewed revision and the required toolchain; do not
install tools or change pins implicitly.

- Use [dashboard/v1](../../modeling/diagram/DASHBOARD.md) for a finite embedded
  dataset: stats, bar charts for comparisons, line charts for ordered trends,
  and tables for exact values. Follow its chart, number and layout constraints.
- Use [dashboard data binding](../../modeling/diagram/REPORT-BINDING.md) for a
  recurring report with the same reviewed layout. Keep the template and full
  replacement payload together. Verify its exact-byte template pin and every
  dataset and stat before binding.
- If “graph” means systems, dependencies or relationships rather than numeric
  data, choose the appropriate diagram from the [profile registry](../../modeling/profiles.json)
  and [diagram starters](../../templates/diagrams/README.md). Do not attempt to
  represent those relationships as chart values.

If the requested type or behaviour does not fit, explain the gap. The dashboard
profile cannot compute aggregates, fetch live data, infer missing values, add a
new chart kind or implement interactive application behaviour. Do not silently
substitute a bar chart for a scatter plot or invent a metric.

## Prepare and review the data

- Write the expected period, category order, units, series meanings and a few
  literal source-row/value pairs separately from the model. Include an expected
  zero and an edge case when the source actually contains them.
- Preserve meaningful order, signs, decimal values and units. A measured zero
  is not missing data. Never turn an unavailable count into a numeric zero;
  mark it clearly in supported plain text or explain why a numeric chart
  cannot be produced from the available facts.
- For comparisons, use matching scope, periods and definitions. Label material
  differences rather than computing an unsupported trend. Totals and stat
  text are supplied values, not automatically derived from chart rows.
- Follow the actual profile document, schema and validator. Create the model
  or payload in the agreed destination, without altering existing hand-written
  files. Keep private source evidence in its approved location.

## Generate and inspect

Use the [command guide](README.md) to build the pinned generator. Run
`diagramgen validate MODEL`, `diagramgen generate MODEL OUT` into a new
output directory, then `diagramgen check MODEL OUT`. For recurring data,
bind the reviewed template and payload to a fresh model first. For an existing
managed project, follow its pinned
[foundrygen plan/generate/check workflow](../../modeling/foundrygen/README.md)
rather than creating a second output inventory. Generation and check alone do
not prove that a bound model came from the current template and payload.

Choose native HTML for an offline standalone dashboard or the explicit Solid
target for a component whose host will handle integration. For a browser
comparison using Tesserae, export `diagramgen tesserae-view MODEL` to a fresh
JSON file and follow the
[Tesserae guide](../../modeling/diagram/TESSERAE.md#dashboard-charts-and-diagram-views).
Do not use the older metric/table-only export for charts.

For a report containing one supported checked bar or line chart and its native
exact-value table, follow the
[checked chart handoff](../documentation-pipeline/chart-handoff.md) from the
retained Foundry checkout. This is narrower than the dashboard profile;
follow the guide's constraints and reviewed renderer, rather than taking
a screenshot of an arbitrary dashboard.

Review the actual output against the separately written source expectations:
category-to-value mapping, series order, units, zero versus unknown, headings
and table cells. Check the actual intended render at phone and desktop widths,
in supported light/dark presentation, with long labels, negative values and
legend/keyboard accessibility as relevant. Do not confuse generated-file
integrity with correct data or visual usability.

Deliver the reviewed source/model, requested output and the validation and
inspection results, identifying unavailable checks as not run. No generated
dashboard is automatically installed, published or integrated into a host.
