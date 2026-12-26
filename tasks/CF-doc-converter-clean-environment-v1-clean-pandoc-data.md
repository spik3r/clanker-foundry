---
id: CF-doc-converter-clean-environment-v1
status: in-progress
owner: Kai Tait
repositories: [spik3r/clanker-foundry]
---

# Isolate Pandoc from per-user data

## Implementation claim

Owner: Kai Tait. Implement the first WS2 slice for a clean Pandoc default.
Before every documentation-pipeline conversion, point Pandoc at a fresh,
private data directory and isolated home/config locations so a user’s local
reference document or defaults cannot change output. Keep the existing built-in
reference behavior as the default; do not add a house-style reference option in
this slice. Update the README with the clean converter recipe and its actual
limits. Test environment and argument isolation with a subprocess stub, and run
a real Pandoc clean → synthetic reference.docx → clean replay when Pandoc is
available. Report real-converter and viewer checks that cannot be run.

### Path-limited handoff

Kai Tait approved this WS2 handoff on 2026-12-26 for exactly
`skills/documentation-pipeline/scripts/docgen.py`,
`skills/documentation-pipeline/tests/test_docgen.py`, and
`skills/documentation-pipeline/README.md`. These paths were listed in the
canonical claims CF-documentation-literal, CF-documentation-pdf-title,
CF-doc-html-diagram-downloads and CF-field-notes-quickstart. The handoff covers
only the clean Pandoc user-data behavior described above; it does not change the
other claims or release any additional files.

Writable files are this task record, the three handed-off paths, and new
immutable Project Memory source/event files under
`.project-memory/tasks/CF-doc-converter-clean-environment-v1/`. No other paths
are in scope.
