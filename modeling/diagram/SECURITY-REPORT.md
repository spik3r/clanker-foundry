# Generate security reports in Word, Markdown and PDF

`security-report/v1` takes reviewed facts for one dependency remediation period
or one vulnerability finding. The profile renders the same text, section order
and table rows in `report.docx`, `report.md` and `report.pdf`. Word uses native
editable headings and tables with styles from the
[blank masters](../../skills/security-report-writer/README.md). Word and PDF
use Letter pages, repeating table headers and page numbers. The generator also
writes `model.json` and `foundry-manifest.json`.

## Generate and check both reports

Run the example from `modeling/diagram` with Go 1.27.4.

```sh
REPORTS="$(mktemp -d)"
go build -o "$REPORTS/diagramgen" ./cmd/diagramgen
for kind in progress finding; do
  "$REPORTS/diagramgen" generate "examples/security-reports/$kind.json" "$REPORTS/$kind"
  "$REPORTS/diagramgen" check "examples/security-reports/$kind.json" "$REPORTS/$kind"
done
```

Open any of the three outputs. The [progress example](examples/security-reports/progress.json)
uses the same fictional snapshots as the [weekly remediation dashboard](examples/remediation/README.md).
The [finding example](examples/security-reports/finding.json) uses a fictional
archive retention issue with a restricted evidence record identifier.

## Use the project pipeline

The existing `diagramgen` entry handles these models. Declare each report as an
output in your project's `foundry.json`, alongside any dashboard or application
outputs. Pin the Foundry checkout that contains this profile.

```json
{
  "projectVersion": "foundry-project/v1",
  "foundry": {"revision": "0123456789abcdef0123456789abcdef01234567"},
  "outputs": [
    {"generator": "diagramgen", "model": "reports/progress.json", "out": "generated/progress"},
    {"generator": "diagramgen", "model": "reports/finding.json", "out": "generated/finding"}
  ]
}
```

Replace the example revision with your checked-out Foundry commit. Run
`foundrygen plan`, `foundrygen generate` or `foundrygen check` using the same project and checkout
arguments described in the [project pipeline guide](../foundrygen/README.md).
`check` detects changes to any of the three formats and to the retained model.
Edit the reviewed JSON and regenerate when facts change. To add Word to an
existing project output, update the Foundry revision and regenerate. The report
manifest records diagramgen version 1.5.0.

## Author a model

Use `formatVersion` `diagram-json/v1`, `profileVersion` `security-report/v1`,
an `id`, a `title` and exactly one of `progress` or `finding`. Start from the
matching example. The [authoring schema](authoring/security-report-v1.schema.json)
helps editors. Go validation also checks unique table labels or evidence IDs,
comparison rules, single-line report text and font coverage.

- **Progress** records the current period, scope, status and reporting owner,
  summary, figures and sources. Priority work, risks and decisions are optional.
  Use a nonnegative integer for a measured count. Omit an unavailable count.
  Set `previousPeriod` only when there is a comparison snapshot. It adds Previous
  and Change columns. Set `comparable: true` only for matching scope
  and counting rules. The generator then subtracts the prior count from the current
  when both are available. An omitted count is shown as **Not reported**. A measure
  left unmarked displays **Not comparable** in the Change column. Use `snapshotNote`
  to explain changes in scope or definitions.
- **Finding** records affected scope, expected and observed behaviour, evidence
  references, confirmed and potential effects, open questions, the proposed fix
  and its acceptance criteria. Label an unassessed rating **Pending triage**.

Use plain text for observations and evidence references. The renderer prints the
text and never follows links or loads attachments. Keep sensitive evidence in its
approved private record. The PDF supports glyphs in the embedded Go fonts and
refuses text it cannot show.
