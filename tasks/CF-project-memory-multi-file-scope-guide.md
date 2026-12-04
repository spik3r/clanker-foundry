---
id: CF-project-memory-multi-file-scope
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Show an exact multi-file Project Memory scope

## Implementation claim

Byte owns this task record, the Project Memory README, restoring the Project
Memory SKILL file byte-for-byte to its reviewed base, and this task's genuine
lifecycle events. The first candidate edited the pinned SKILL file; the
model-builder demo correctly detected historical source drift. Keep that input
and every historical manifest unchanged. Show one `--files` followed by two
separate shell arguments in the README, quote a path with a space, and show how
to verify the recorded scope before editing. No helper, schema, workflow or
consumer changes.

Verify the real helper in a disposable Git repository: the example validates
both changed paths, a comma-joined typo covers neither, a literal comma path
remains valid, and a repeated flag is refused. Run repo validation and the pinned
lifecycle demo checks. Verify committed coverage without editing prior records.
