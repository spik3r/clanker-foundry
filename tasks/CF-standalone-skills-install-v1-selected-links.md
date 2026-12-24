---
id: CF-standalone-skills-install-v1
status: completed
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Install only selected skills without GNU Stow or global wiring

## Implementation claim

Byte owns the new files `scripts/install-skills.py`,
`tests/test-install-skills.py`, `docs/standalone-skills.md`,
`.github/workflows/standalone-skills-install.yml`, this task record, and
its own new immutable Project Memory source and events.

Provide a standalone Python 3 command for explicitly selected skills from an
existing Foundry checkout. Choose user or project scope and Codex, Claude or
both; require a named existing project root, default the explicit user scope
to its home directory, and show resolved destinations before any mutation.
Provide a dry-run by default, an explicit apply mode, and a read-only check.
Directory symlinks keep one canonical checkout and preserve references resolved
from the real SKILL.md path; the checkout must remain available. Do not copy or
download skills, install dependencies, set global instructions, write a
manifest or modify existing skill files.

Preflight every selected source, destination parent and link before writing.
Refuse symlink child parents, non-directory parents, existing unrelated files,
directories and dangling links; only accept an existing link to the exact
selected source. Apply without replacing links, keep repeat runs idempotent,
and on ordinary failure remove only links and empty directories created by that
invocation. State the stable-directory/no-concurrent-writers assumption and
do not claim transaction or crash recovery. Operate only on explicit scope.

Keep the claimed Stow, project-setup, pack validation, existing installer tests,
catalogue, quickstart, existing guides, skill files, generator/runtime/workflow
files and consumer repositories unchanged. The new path-scoped CI workflow
runs just the standalone installer regression on Ubuntu with read-only
contents permission; no changes to existing workflows, routing or gates.

Test actual commands in disposable roots (including spaces), default no-write
and check, explicit apply, selected-only installation, user/project scopes,
relative reference resolution, idempotence, conflict preflight, dangling links,
invalid selections, symlinked parents and ordinary mid-apply failure rollback.
Verify pack validation, Python syntax and committed Project Memory evidence.
Distinguish actual installed files from untested client discovery. No personal
installation, network test, deployment or merge.

## Scheduling coverage successor claim

Byte owns this bounded successor after the integration lead's explicit handoff
of the workflow inventory entry. The canonical historical CI scheduling claim
CF-ci-scheduling-v1 (record blob 2fba7cf4e523decfbb9677c36ce04847f3904761)
has a single complete frontier and merged PR112 with green checks. The earlier
foundation and shared-base workflow test scopes also have completed frontiers
and merged, verified PRs. Preserve their records and all other existing checks.

PR288 exact head 8b248934f35ae671b96bf36fb1d3470f1a2862f8 failed the strict
workflow inventory assertion because the new standalone workflow had no
scheduling coverage. Hosted lifecycle/workflow suite passed 220 of 221 tests;
local current-main workflow suite passes 50 of 50 and the exact PR head fails
only the inventory assertion. This successor supersedes only the earlier
standalone workflow path-scoped scheduling sentence in the Implementation claim.

Edit only the new standalone-skills-install.yml workflow name, triggers and
concurrency, and add its exact filename stem to the existing strict workflow
inventory in tests/project-memory-workflow.test.mjs. Use the same unfiltered
pull_request (including forks), main and all-tags push, manual entrypoint, and
workflow-scoped concurrency contract as the other maintained workflows. Keep
the existing standalone job body and read-only permissions unchanged. No path
filter exception, skipped tests, weakened assertions, old workflow changes,
new runners, settings, deployment, other task edits or global installation.

This record and new immutable source/events join the original five maintained
paths and the one inventory test path in the fresh completion snapshot. Preserve
all prior events and the other reviewed standalone files; no history rewrite.
Run the full unchanged Project Memory lifecycle/workflow suite (the four existing
scheduling scenario tests now also exercise this workflow), standalone Python
regression, pack and syntax checks, native linked-skill consumer replay and
committed actual-base Project Memory validation. Prove the old inventory
failure and a wrong-header rejection without changing maintained tests beyond
the inventory addition. Fresh independent review and exact hosted checks
remain merge gates.

## Integration closeout claim

Owner: Byte. Record only the merged bounded implementation from PR #288 as completed in this canonical task record. Preserve every original claim, source snapshot and event. Before changing status, verify the sole complete frontier `e7303519-928d-43ff-b716-dae2195365e5`, exact PR head `91f6f008cfc0f4f1462a3d48e6a55180efc3e1e3`, merge `c3fc697aed7ab29c7497510d8fa3e120b4ffc8da` as an ancestor of current main, and the completion snapshot's 6 maintained path blobs and modes still matching current main. Require successful exact-head PR and postmerge workflow receipts. This metadata-only claim changes only this task record and its own append-only Project Memory source and events. It does not modify the product, existing tests, ownership of other tasks, installation, publication or deployment. It does not close any parent acceptance or confer release authority.

## Integration closeout

[PR #288](https://github.com/spik3r/clanker-foundry/pull/288) merged as `c3fc697aed7ab29c7497510d8fa3e120b4ffc8da`, with exact reviewed head `91f6f008cfc0f4f1462a3d48e6a55180efc3e1e3`. Original complete event `e7303519-928d-43ff-b716-dae2195365e5` (run `ba15b40a-bbe9-4b59-935d-3e457c0e561a`, source revision `19c9c0fdf312216ed9834281763555ee820cb0bd`) is retained. The merge is an ancestor of main and all 6 completion snapshot path blobs and modes were independently rechecked against current main before closeout. Exact PR-head and merge-push workflow counts were 11/11 and 11/11 successful, respectively (PR: validate 51464976338, project-memory-conformance 51464976249, standalone-skills-install 51464976222; push: standalone-skills-install 51465794581, validate 51465794542, project-memory-conformance 51465794618).

The initial inventory failure and the corrective successor stay recorded separately. The final completion records installer 13/13, lifecycle/workflow 225/225, native consumer replays and strict scheduling controls. No actual user installation, running-client discovery or scheduler cancellation timing was qualified. This closeout changes task metadata only; no new product verification or release is claimed.
