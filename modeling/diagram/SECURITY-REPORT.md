# Generate security reports in Word, Markdown and PDF

`security-report/v1` takes reviewed facts for one dependency remediation period
or one vulnerability finding. The profile renders the same text, section order
and table rows in `report.docx`, `report.md` and `report.pdf`. Word uses native
editable headings and tables with styles from the
[blank masters](../../skills/security-report-writer/README.md). Word and PDF
use Letter pages, repeating table headers and page numbers. The generator also
writes `model.json` and `foundry-manifest.json`.

## Generate and check both reports

Run the example from `modeling/diagram` with Go 1.27.4. Continue only if
the block succeeds, and keep the same shell for the review exercise below.

```sh
REPORTS="$(mktemp -d)" && (
  go build -o "$REPORTS/diagramgen" ./cmd/diagramgen || exit "$?"
  for kind in progress finding; do
    "$REPORTS/diagramgen" generate "examples/security-reports/$kind.json" "$REPORTS/$kind" || exit "$?"
    "$REPORTS/diagramgen" check "examples/security-reports/$kind.json" "$REPORTS/$kind" || exit "$?"
  done
)
```

Open any of the three outputs. The [progress example](examples/security-reports/progress.json)
uses the same fictional snapshots as the [weekly remediation dashboard](examples/remediation/README.md).
The [finding example](examples/security-reports/finding.json) uses a fictional
archive retention issue with a restricted evidence record identifier.

## Review exercise: an intact but superseded report

After the first example, compare **Overdue findings** against the two source
snapshots. In Markdown, Word and PDF, expect `0 | Not reported | Not comparable`
under Current, Previous and Change. Zero is a measured count; the previous
count is missing and the snapshots cover different queues.

Run this fictional correction from the same directory and shell, with Python 3
and `shasum` available. It leaves the original report in `$REPORTS/progress`.

```sh
(
  set -eu
  original=examples/security-reports/progress.json
  corrected="$REPORTS/progress-corrected.json"
  python3 - "$original" "$corrected" <<'PY'
import json, sys
from pathlib import Path

model = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
report = model["progress"]
report["summary"] = "Fictional correction: the current overdue count is two."
report["sources"] = ["Fictional correction for this exercise; not approved for sharing."]
next(row for row in report["measures"] if row["name"] == "Overdue findings")["current"] = 2
Path(sys.argv[2]).write_text(json.dumps(model) + "\n", encoding="utf-8")
PY
  shasum -a 256 "$REPORTS"/progress/* > "$REPORTS/progress.before.sha256"
  "$REPORTS/diagramgen" check "$original" "$REPORTS/progress"
  result=0
  "$REPORTS/diagramgen" check "$corrected" "$REPORTS/progress" || result=$?
  test "$result" -eq 3 || { echo "Expected report drift (exit 3); got $result" >&2; exit 1; }
  shasum -a 256 "$REPORTS"/progress/* > "$REPORTS/progress.after.sha256"
  cmp "$REPORTS/progress.before.sha256" "$REPORTS/progress.after.sha256"
  "$REPORTS/diagramgen" generate "$corrected" "$REPORTS/progress-corrected"
  "$REPORTS/diagramgen" check "$corrected" "$REPORTS/progress-corrected"
)
```

The first check says the old report still matches its original input. The
second rejects it against the correction without changing its files. In real
work, get the current approved model and its expected SHA-256 from the review
record, independently of the report folder. Compare `shasum -a 256` of the
selected model with that expected digest before checking or regenerating.
Neither a matching hash nor a drift check tells you which model was approved.

## Use the project pipeline

To try both reports in a separate project, set `FOUNDRY` to the absolute path
of a clean Foundry checkout that has this guide and the report examples. Use Go
1.27.4 on your PATH. The first build of `diagramgen` may need network access to
download the Go modules pinned by the checkout.

```sh
(
  set -eu
  : "${FOUNDRY:?Set FOUNDRY to the absolute path of your checkout}"
  test -z "$(git -C "$FOUNDRY" status --porcelain)" ||
    { echo "Use a clean Foundry checkout" >&2; exit 2; }
  revision="$(git -C "$FOUNDRY" rev-parse HEAD)"
  demo="$(mktemp -d)"
  mkdir -p "$demo/project/reports"
  for kind in progress finding; do
    cp "$FOUNDRY/modeling/diagram/examples/security-reports/$kind.json" \
      "$demo/project/reports/$kind.json"
  done
  cat > "$demo/project/foundry.json" <<JSON
{
  "projectVersion": "foundry-project/v1",
  "foundry": {"revision": "$revision"},
  "outputs": [
    {"generator": "diagramgen", "model": "reports/progress.json", "out": "generated/progress"},
    {"generator": "diagramgen", "model": "reports/finding.json", "out": "generated/finding"}
  ]
}
JSON
  go -C "$FOUNDRY/modeling/foundrygen" build -o "$demo/foundrygen" ./cmd/foundrygen
  for command in plan generate check; do
    "$demo/foundrygen" "$command" --project "$demo/project" --foundry "$FOUNDRY"
  done
  printf 'Project: %s\n' "$demo/project"
)
```

Expect `create` for both outputs in the first plan, then `generated` and `ok`.
The copies under `reports/` are the editable, reviewed inputs. Open the Word,
Markdown or PDF files under either `generated/` subdirectory. To verify drift
detection, edit a generated `report.md` in this disposable project and rerun
`check`. It reports the modified file without repairing it. Rerun `generate`
to restore the report, or edit the reviewed JSON to change the underlying facts.

For an existing project, add report entries to your own `foundry.json` rather
than replacing it. See [the project pipeline guide](../foundrygen/README.md) for
pinning and output paths. `check` detects changes to any of the report formats
and the retained model. To add Word to older security report outputs, upgrade
the Foundry pin and regenerate. The version that introduced Word records
diagramgen 1.5.0 in the report manifest.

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
refuses text it cannot show. An unsupported glyph stops the whole generated
bundle, including Word and Markdown. A previous output can still be present;
do not use it as the current report.

### Preserve required exact text

For an approved name or verbatim quote, keep the exact text in the reviewed
model. Do not silently substitute or transliterate it. If the report is needed
before the font can represent the text, copy an existing
[blank Word or Markdown master](../../skills/security-report-writer/README.md)
into the approved private workspace and prepare a separate **Manual draft for
review**. Compare its text with the approved evidence and check how it displays
in your local editor with a font that supports it. Keep the draft outside the
generated output folder and have the exact file reviewed for the intended
reader. It is not a Foundry-generated or drift-checked report.

If the affected text is purely decorative, a reviewer may approve an explicit
model edit and regenerate. That changes the reviewed source; it is not a
verbatim fallback.

## Choose a format for the reader

The generated PDF has selectable text but is not tagged: it does not identify
headings and tables for assistive technology. If the reader needs to navigate
the report by headings or inspect table contents, offer a separately reviewed
Word or Markdown file. The Word output has native headings and editable tables
with a marked header row. How navigation and tables work depends on the
reader's editor, viewer and assistive technology. Check the exact file with
the tools the reader uses rather than assuming accessibility compliance.

## Share only the reviewed report

Create a separate reviewed model for the intended audience. Before sharing,
have someone authorised for that audience review the exact report, including
its title, evidence references, links and any metadata or attachments. The
renderer does not redact supported text. A successful `check` verifies
generated bytes, not whether the recipient may see them.

For the fictional project above, once its progress PDF has been reviewed, set
`PROJECT` to the project path printed by the example. Stage only that PDF:

```sh
(
  set -eu
  : "${PROJECT:?Set PROJECT to your reviewed project path}"
  reviewed="$PROJECT/generated/progress/report.pdf"
  staging="$(mktemp -d)"
  cp "$reviewed" "$staging/progress-report.pdf"
  cmp "$reviewed" "$staging/progress-report.pdf"
  printf 'Review this staged file before sharing: %s\n' "$staging/progress-report.pdf"
)
```

Share the approved file, not the generated directory. Keep the source model,
retained `model.json`, `foundry-manifest.json`, sibling formats and other
evidence internal by default. If the approved file changes, review the new
bytes and stage a fresh copy. `cmp` checks the copy, not the approval.

## Review exercise: conflicting evidence and missing chronology

In the [fictional catalogue model](examples/security-reports/chronology.json),
a screenshot records a blank owner in one demonstration row on 22 November.
Two notes dated 22 November disagree: one says “resolved”; the other records
a draft correction and no verification. The notes lack comparable times and
time zones, so their order cannot be inferred. A separate 24 November review
sheet records verification **not run**, not a failed test or a verified fix.

From `modeling/diagram`, use a built `diagramgen`:

```sh
REPORTS="$(mktemp -d)"
diagramgen generate examples/security-reports/chronology.json "$REPORTS/chronology"
diagramgen check examples/security-reports/chronology.json "$REPORTS/chronology"
```

Compare the report with these four approved observations before sharing.
Expect one reported display issue, both accounts explicitly attributed, and
verification pending. Keep unapproved appendix references and dependent
claims out of the model, including free text and metadata. Ask the owner
to reconcile the notes and identify any approved change; record verification
only when evidence supports it. To check the review boundary, imagine a
drift-clean report that instead says “first the issue was resolved” or
“verification passed.” Neither is supported, even if the bytes verify.
