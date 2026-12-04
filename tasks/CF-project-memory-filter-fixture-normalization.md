---
id: CF-project-memory-filter-fixture
status: in-progress
owner: Foundry lifecycle test contributor
repositories: [spik3r/clanker-foundry]
---

# Stage the normalized blob before the visibility test

## Implementation claim

Own only tests/project-memory.test.mjs, this task record, and new
Project Memory evidence. Make the clean-filter fixture explicitly stage
and assert the filtered bytes before setting visibility flags. Cover a
real filtered worktree change without accepting unstaged content. Keep
production code, existing checks, historical evidence, workflow
permissions, and other pull requests unchanged.
