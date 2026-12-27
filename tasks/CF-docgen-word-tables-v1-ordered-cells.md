---
id: CF-docgen-word-tables-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Check ordered Word tables and repeating header declarations

## Implementation claim

Byte owns a local test-only change based on main
`30c81e704e9ce4dc428498910a2ffadae318cfab` limited to
`skills/documentation-pipeline/tests/test_docgen_word_tables.py`,
this task and its new immutable Project Memory records. Use a fictional
64-row report and the documentation CLI's Word-only build. Check native
heading styles, ordered table headers and cells, and first-row header
declarations in the exported Word XML. Challenge those checks with altered
XML that still passes basic presence checks.

Preserve all other tests, fixtures, converter code, templates, defaults,
documentation, dependencies and workflows. Leave paper size and rendered
pagination outside these assertions. Run focused discovery, regression
controls, available related tests, pack and whitespace checks, and exact
committed Project Memory validation. Retain a local bundle for review.
