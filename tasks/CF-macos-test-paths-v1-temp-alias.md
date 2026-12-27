---
id: CF-macos-test-paths-v1
status: in-progress
owner: Claude
repositories: [spik3r/clanker-foundry]
---

# Run path tests under a symlinked temporary directory

## Implementation claim

Claude owns this test-only fix on base
5cfc876. On macOS the default temporary directory is under `/var`, a symlink to
`/private/var`. Some tests compare paths that the product resolves with the
unresolved temporary path and fail. A separate inventory test creates a filename
with an invalid UTF-8 byte, which APFS refuses with `EILSEQ`.

Change only these test files, this task and its immutable Project Memory records:

- `modeling/lifecycle/builderdemo/prepare_test.go`
- `modeling/lifecycle/proposalreplay/host_test.go`
- `skills/documentation-pipeline/tests/test_figure_handoff.py`
- `skills/documentation-pipeline/tests/test_chart_handoff.py`
- `tests/build-inventory.test.mjs`

Resolve each affected test's own temporary root where it is created. Keep every
comparison. In the inventory test, tolerate only `EILSEQ`, only while creating
the invalid UTF-8 filename, and report that case with a diagnostic. Any other
error must still fail, and the other three cases must still run.

Do not change product code, CI, fixtures or dependencies. Earlier task records
that name these files with status review or in-progress keep their own identity,
owner and status; this claim does not take them over. Failures caused by a local
Pandoc or Node version that differs from the CI pin are outside this task.
