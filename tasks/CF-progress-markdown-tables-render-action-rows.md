---
id: CF-progress-markdown-tables
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Render progress report action rows as Markdown tables

## Implementation claim

Change only `templates/progress-report/progress-report.md`, with additive
Project Memory records for this task. Replace the bare pipe-separated
placeholder lines in Next milestones, Risks and blockers, and Decisions
needed with valid GitHub-flavored Markdown tables. Keep the existing
fill-in prompts and precede each with an explicit three-column header and
separator. Leave unrelated template content, examples, and Word and
Google Docs assets unchanged. Do not modify the generator or workflows.

Verify with the existing local Markdown parser that the base emits no
tables and the candidate emits exactly three, each under its intended
section and with its expected ordered header and single placeholder row.
Review the patch to confirm no other table syntax or template content
changes. Do not claim native document or browser validation.
