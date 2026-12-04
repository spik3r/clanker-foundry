---
id: CF-project-memory-multi-file-scope
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Show an exact multi-file Project Memory scope

## Implementation claim

Byte owns only `skills/project-memory/SKILL.md` and this task's genuine
lifecycle evidence. Show one `--files` followed by two separate shell
arguments, quote a path with a space, and verify the recorded scope before
editing. Keep exact paths, existing comma-containing filenames, deletion
semantics, and scope replacement on resume unchanged. No helper, schema,
workflow or consumer changes.

Verify the real helper in a disposable Git repository: the two-file example
validates both changed paths, a comma-joined typo covers neither, a real
comma-containing path remains valid, and repeating the flag is refused.
Run repository validation and verify the committed lifecycle diff.
