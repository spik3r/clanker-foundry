---
id: CF-docgen-image-descriptions-v1
status: in-progress
owner: Claude documentation test contributor
repositories: [spik3r/clanker-foundry]
---

# Bind native Word image descriptions to their own drawings

## Implementation claim

The Claude documentation test contributor owns this bounded test addition for
issue #304, on branch `claude/word-image-descriptions-304` from main
`5cfc876`. Exact writable paths are the new
`skills/documentation-pipeline/tests/test_docgen_image_descriptions.py`, this
task record, and this task's own new immutable Project Memory source and events.

Export a fictional model with two distinct fictional PNG images to Word through
the docgen entry point. For each drawing, read `wp:docPr/@descr` and resolve the
`a:blip/@r:embed` value in that same drawing through
`word/_rels/document.xml.rels` to the media bytes. Compare each description with
the exact authored text for those image bytes. Do not hardcode generated media
names or relationship IDs.

In disposable DOCX copies, remove a description, alter one, and swap the two
while keeping both strings and both media parts. Each copy must fail the
description oracle. Check captions, media and the table separately, so those
checks still pass on each copy.

Do not change the exporter, models, templates, existing tests, CI, dependencies
or other tasks. If the exporter loses a description, stop and report it. The
claim covers Word metadata only, not Word viewers, screen readers, PDF
accessibility or Google Docs import. It grants no merge or release authority.

## Validation plan

Run the new test and full documentation test discovery with the local Pandoc,
and compare discovery failures with the unchanged base. Run the pack validator,
whitespace checks and committed Project Memory validation. The existing
`documentation-exports` CI job runs the test with pinned Pandoc 3.14 and rejects
skipped tests; report its result separately.
