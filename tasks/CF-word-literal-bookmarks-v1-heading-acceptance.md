---
id: CF-word-literal-bookmarks-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Resolve native Word bookmarks in the two literal document checks

## Implementation claim

Kai Tait approved a narrow handoff to Byte on main
`c92a2dc3b8459e9d057c38762759d9a2987b8a50` for the Word bookmark
assertions in exactly two methods of
`skills/documentation-pipeline/tests/test_docgen.py`:

- `DocgenTests.test_html_and_word_preserve_structure_and_literal_text`
- `DocgenTests.test_author_braces_are_literal_in_document_headings`

Factor those two assertion blocks into one private test assertion for
their distinct fixtures. Preserve every other assertion and all existing
input and output behavior. Validate heading-local and section bookmarks,
literal titles, section text and exact native hyperlink destinations.
Use real exports, damaged XML controls and the repository checks.

This handoff leaves CF-doc-converter-clean-environment-v1,
CF-documentation-literal, CF-documentation-pdf-title and
CF-doc-html-diagram-downloads otherwise unchanged. It does not release
any other methods, converter behavior, README, navigation tests, fixtures
or workflows. The only other writable paths are this task and its own new
immutable Project Memory source and events. Retain a local review bundle.
