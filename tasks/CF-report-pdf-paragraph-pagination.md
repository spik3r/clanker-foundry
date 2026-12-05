---
id: CF-report-pdf-paragraph
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Keep long report paragraphs inside PDF pages

## Implementation claim

Change only `modeling/diagram/securityreport/pdf.go` and its focused regression
in `report_test.go`. Paginate paragraphs taller than a page and keep the heading
with the first line if the first paragraph and heading cannot fit on one page.
Preserve ordinary paragraph placement, labels, ordering, footer and table
behaviour.

Use fictional report fixtures, rendered position and raster checks, and
compare stock, Word, Markdown and model bytes. No model, schema, emitter
contract, real data, browser, release or deployment changes.
