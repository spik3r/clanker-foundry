---
id: CF-macos-test-paths-v1
status: review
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

## Result

The product resolves these paths on purpose: `builderdemo` documents output under
the resolved work parent, `proposalreplay` resolves writable paths before its
checkout containment check, and the figure and chart handoffs resolve a tool
before they check its bytes. The tests now start from a resolved root. No
assertion changed.

Observed on macOS with Go 1.27.0, Python 3.15.2 and Node 26.0.0. Each suite ran
with the default, a canonical and a symlinked `TMPDIR`:

| Suite | Before | After |
|---|---|---|
| `builderdemo`, `proposalreplay` | 4 failures (2 tests, 2 subtests) with default and symlinked; 0 with canonical | 0 in all three |
| Documentation unittest (55 tests) | 15 failures, 1 error with default and symlinked; 3 failures, 1 error with canonical | 3 failures, 1 error in all three |
| `build-inventory` (5 tests) | 1 failure in all three | 0 in all three, with a diagnostic for the case not run |

The four remaining documentation failures also occur on the base with a
canonical `TMPDIR`. They are in the Pandoc output tests; the local Pandoc is
3.9.0.2 and CI pins 3.14. One more test was skipped because Typst is not
installed. The macOS run does not exercise the invalid UTF-8 filename case.

Temporary mutations of the inventory test showed that `EILSEQ` from another
fixture and `EACCES` from the tolerated fixture both fail, that a creatable file
runs the case, and that the symlink case still runs after the refused one.
`go vet ./...` and `go test -race -count=1 -p 4 ./...` passed in
`modeling/lifecycle`. Linux was not run locally.
