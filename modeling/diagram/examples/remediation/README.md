# Generate weekly remediation reports from one model

Use the same reviewed facts for a generated HTML report and an
[editable internal brief](../../../../templates/progress-report/weekly-remediation-example.md).
This fictional example uses two
[pinned Tesserae snapshots](https://github.com/spik3r/tesserae/tree/2ae07263f84ff23535ea193588d2b189c633810c/examples)
as the source. The JSON payloads in this folder are derived examples, not a
second place to maintain operational facts.

- [The model](template.json) fixes the layout, table columns and metric labels.
- [Period A](period-a.json) and [period B](period-b.json) replace all queue
  rows and stat values. The date is in the payload, not the fixed subtitle.
- An overdue count that was not measured displays as **Unknown**. A measured
  zero displays as **0**. A closure counts only after verification within the
  stated scope. The renderer does not calculate or verify those counts.

From `modeling/diagram`, with Go 1.27.4:

```sh
(
set -eu
WORK="$(mktemp -d)"
go build -o "$WORK/diagramgen" ./cmd/diagramgen
for period in a b; do
  "$WORK/diagramgen" bind examples/remediation/template.json \
    "examples/remediation/period-$period.json" > "$WORK/$period.json"
  "$WORK/diagramgen" generate "$WORK/$period.json" "$WORK/$period" >&2
  "$WORK/diagramgen" check "$WORK/$period.json" "$WORK/$period" >&2
done
printf '%s\n' "$WORK"
)
```

Open `a/dashboard.html` and `b/dashboard.html` in that directory. On a narrow
screen, scroll the queue table horizontally to see the status column. Check that
A has Documentation and an unknown overdue count; B has Service Reliability
instead, zero overdue items and one verified closure. In B, reviewing who
owns verification is a decision about the queue, not evidence of a pending fix.

For a new period, start with the current reviewed aggregate facts, not a prior
output. Replace the full payload and keep the hash of the exact reviewed model
bytes. The [binding guide](../../REPORT-BINDING.md) explains which changes
require a new pin. Keep raw evidence in the approved restricted record.

For a printable report, the [security report profile](../../SECURITY-REPORT.md)
generates a Markdown brief and PDF. Its [progress example](../security-reports/progress.json)
uses the same reviewed fictional snapshots and records why the period counts
cannot be compared.
