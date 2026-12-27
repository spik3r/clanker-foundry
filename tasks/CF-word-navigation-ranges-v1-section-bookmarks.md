---
id: CF-word-navigation-ranges-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Resolve native Word navigation through heading and section bookmarks

## Implementation claim

Byte owns a local acceptance-only follow-up on main
`3f72d63477042aa20e2cf4cd0f9e583d42519950` after the explicit release in
CF-docgen-navigation-receipts. Scope is limited to
`skills/documentation-pipeline/tests/test_docgen_navigation_outputs.py`,
this record and its new immutable Project Memory source and events.

Accept a paired bookmark within the heading paragraph or a section
bookmark immediately preceding that heading. Require unique names and IDs,
ordered native headings and exact internal links, labels, source pages and
destinations. Exercise both layouts and reject damaged ranges and targets.
Preserve the original export and swapped-link checks. Leave other tests,
converter code, models, documentation, dependencies and CI untouched.

Compare focused native navigation tests with main, exercise the Word-only
CLI, run pack, whitespace and committed memory checks and retain a local
review bundle. No viewer, pagination or PDF acceptance is implied.
