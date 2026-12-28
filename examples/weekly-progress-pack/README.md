# Weekly progress pack

This isolated, fictional pack traces two weekly Northstar Telemetry snapshots
through an architecture view, a BPMN-style release process, an operational
dashboard and an editable progress report. It contains no real operational
records or deployment instructions.

## Review order

1. Read [the initial notes](source/brain-dump.md) and the structured
   [fictional facts](source/facts.json). The exact source-byte identity is in
   [source-pin.json](source/source-pin.json).
2. Review the separately written
   [acceptance checklist](acceptance/acceptance.md), literal
   [expected values and relationships](acceptance/expected.json), and
   [BDD scenarios](acceptance/progress-pack.feature). These were authored
   before the profile models and generated output.
3. Inspect the [source-to-profile binding map](models/traceability.json),
   [architecture](models/architecture.json), [process](models/process.json),
   [dashboard template](models/dashboard-template.json), and
   [report input template](models/report-template.json).
   See the [independent review record](acceptance/review.md) for the review
   findings and how the final bindings address them.
4. Run the reproducible build and review its actual HTML, SVG/BPMN, Word and
   PDF files. The process diagram and the report are separate outputs; the
   current profiles do not bind a checked multi-figure bundle into a report.

The report input template is not a Foundry report-binding feature. The small
Python projector maps reviewed source facts into the existing
`security-report/v1` model, then `diagramgen` owns Markdown, Word and PDF
rendering. Dashboard periods use the existing `dashboard-data/v1` binding
contract. The source SHA-256 pin is checked before projection; a changed source
with an unchanged pin is refused.

## Pins and tools

The project pins Foundry to `448a3c57f58b9a5aed51fec33207e011f033a725`.
Build `diagramgen` and `foundrygen` from a clean checkout at that revision with
Go 1.27.4. Tesserae is pinned to the reviewed WS3 merge
`98bbd7abacfa333448c3b3a38c5250707a93e594`; its post-merge Node 22 and 24
checks passed. Flexgo v0.1.2 remains the reviewed terminal consumer pin in
`modeling/tui/go.mod`; this pack has no terminal interface, so it does not
produce a Flexgo view. The pack run pins Node.js 24.24.0. It does not use
Pandoc or Typst: the existing Go report profile emits Word and PDF directly.

Set `FOUNDRY` and `TESSERAE` to clean checkouts at those exact revisions. The
set `NODE` to the Node.js 24.24.0 executable. The first run needs network
access for the pinned Go toolchain and modules. The script keeps its
toolchain/module/build caches under the temporary work directory.

```sh
FOUNDRY=/path/to/foundry-at-448a3c5 \
TESSERAE=/path/to/tesserae-at-98bbd7a \
NODE=/path/to/node-v24.24.0/bin/node \
examples/weekly-progress-pack/scripts/run.sh
```

`run.sh` verifies both checkout revisions and clean worktrees, validates every
model, builds a fresh project, runs `foundrygen plan`, `generate` and `check`,
renders matching Tesserae views, inspects the generated files, and performs
negative controls. It compares two clean generated projects in the same run;
this is a deterministic replay on one host, not evidence from a second
physical machine. It prints the retained temporary review directory so a
reader can open the output files. No files outside that temporary directory
are generated or changed.

## Limits

The data is fictional and shows counts supplied by its source; the generators
do not verify live telemetry or operational truth. The Word output uses the
existing editable report profile. PDF page geometry and visible text are
inspected, but Google Docs import and accessibility conformance are not
claimed. `dashboard/v1` covers one dashboard model at a time. A future checked
multi-figure report must define a source-bound attachment contract before it
can be represented here.
