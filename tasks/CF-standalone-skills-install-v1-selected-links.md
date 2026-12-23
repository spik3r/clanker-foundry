---
id: CF-standalone-skills-install-v1
status: in-progress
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
