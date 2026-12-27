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

## Observed validation

With local Pandoc 3.9.0.2, the five new tests pass and the exporter keeps both
descriptions. Removing either description, altering either one, or swapping the
two fails the description oracle. The caption, media and table checks still pass
on every changed copy. On the swapped copy, an unordered check for both strings
and both images also passes, so only the per-drawing pairing finds the fault.

Two faults placed in a scratch copy of the exporter also failed the new tests:
using the caption as the description, and giving both images the same one.

Full documentation discovery ran 55 tests before the change and 60 after it.
The same 16 failures and errors occurred in both runs. Four are bookmark
differences in the older local Pandoc; twelve come from the macOS temporary
directory symlink and disappear with a resolved `TMPDIR`. One PDF test skipped
because Typst is not installed locally. This task leaves these failures alone.

Pinned Pandoc 3.14 was not run locally. Its result comes from the
`documentation-exports` job on the pull request.
