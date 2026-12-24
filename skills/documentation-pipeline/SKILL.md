---
name: documentation-pipeline
description: Use when creating or maintaining practical reference, procedure or explanation pages from verified material, especially when the same content needs Markdown, blog HTML, Word or PDF. Skip for a one-off copy edit, a design specification or a publishing request by itself.
---

# Documentation pipeline

Write the reference someone returns to when they need to use, check or change
a system. Copy the [starter model](assets/model.json), then validate and render
it using the [command guide](README.md). Keep one reviewed
`documentation/v1` model and its local figure assets as the editable source.
Use Python docgen, not diagramgen, for this profile.

## Run the documentation pipeline

Use Python 3.10 or later. Resolve this SKILL.md's real path when installed as
a client link; keep the Foundry checkout available. From the Foundry root,
run the following Markdown-only example. From another directory, first set
`SKILL_FILE` to the absolute path to this SKILL.md (it may be a Codex or Claude
skill symlink).

```sh
(
  set -eu
  skill_file=${SKILL_FILE:-skills/documentation-pipeline/SKILL.md}
  skill=$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve(strict=True).parent)' "$skill_file")
  model="$skill/examples/field-notes.json"
  preview=$(mktemp -d)
  python3 "$skill/scripts/docgen.py" validate "$model"
  python3 "$skill/scripts/docgen.py" build "$model" \
    --format markdown --out "$preview/guide"
  printf 'Open %s\n' "$preview/guide/markdown/trail-status.md"
)
```

For your own guide, replace `model` with the reviewed model's path and keep
its assets at the model-relative paths. Build in a new output directory.
Repeat `--format` to select `markdown`, `html`, `docx` or `pdf`; omitting it
builds all four. Markdown needs only Python. HTML and Word need Pandoc,
and PDF needs Pandoc and Typst. The [command guide](README.md) identifies
the tested converter versions and output paths. If a selected tool is
unavailable, state which format was not produced.

For a PNG figure derived from a checked native diagram, follow the
[checked figure handoff](figure-handoff.md) before building the document.
It checks one diagram's native bundle and raster identity; it does not
attest editorial correctness or promise identical raster bytes on every
machine. Review the figure, alternative text and caption in the actual output.

For one supported checked bar or line chart PNG with its adjacent native exact-value
table, follow the [checked chart handoff](chart-handoff.md) from the retained
Foundry checkout. It does not accept unsupported charts or multi-figure reports.
Keep the table and caption readable and review the full-size chart as the
guide describes.

## Relevance

Name one reader role and list the jobs they return to do. For each job, write
the question they ask at the point of work. Include the state, rules, access or
next action they need to answer it. Give roles with different jobs or access
their own models.

Describe the working system in present tense. Name the screen, field, command,
input and observable result where they matter. While the system is being
built, draft in the voice the published reference will use. Mark that version
as a draft in the review handoff. Check it against the delivered system before
presenting it as current guidance.

## Chunking

Put the most frequent lookup answers on the root page. Open each section with
the answer and keep one subject per section. If a section needs several
decisions or a long sequence, split it into smaller labelled chunks or a
linked child page.

Use procedure child pages for work that needs its own sequence. Include the
prerequisites and a way to check the result. Put implementation history,
design rationale and deeper explanations on child pages with specific titles.
Keep each fact in one place readers can return to.

## Labelling

Use the words readers see in the product or use when they search. Label a
reference section with the question it answers, such as “Where do I check the
current status?” Use an action for a procedure title, such as “Send the weekly
trail update.” A reader should be able to choose a section or child page from
its label alone.

## Presentation

| What the reader needs | Model block |
| --- | --- |
| A fact or where to find something | Short paragraph |
| A sequence of actions | Numbered steps |
| A set of requirements or inputs | Bullets |
| A comparison, status choice or decision rule | Table |
| A command, configuration value or worked input | Code |
| A relationship or numerical pattern | Diagram or chart with alternative text and a caption |

Keep figures readable at the size the reader sees. Keep their editable
sources with the project.

## Review and render

1. Pick one real reader task at a time. Find the answer from the headings and
   links, then use it to make the decision or complete the action. Check
   prerequisites, current labels, expected results and common exceptions
   against the system or confirm them with its owner. Record open questions
   in the review handoff.
2. Validate the model and open the formats the reader will receive. Check
   navigation, list order, tables, figure descriptions and page breaks.
3. Review changes to the model and assets with changes to the product.
   Regenerate the exports when the model or shared templates change.

The [Field Notes example](examples/field-notes.json) shows a reference with
linked procedure and background pages. The four principles draw on the
[Information Mapping methodology](https://informationmapping.com/pages/information-mapping-methodology).
