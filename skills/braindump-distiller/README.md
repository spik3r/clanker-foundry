# braindump-distiller

Turns unstructured notes into a plan, a short professional summary, an internal security
triage brief, or a private
defensive disclosure draft. The writing modes use the supplied evidence and leave
unknowns explicit; they do not perform an investigation.

## When to use

Use when you want to organise a brain dump, explain work already done, or prepare
a draft for human review. For example: “Turn these notes into a short professional
summary,” “Write a one-page internal vulnerability triage brief,” or “Draft a private bug bounty report from these notes. Keep the
observed impact separate from possibilities.” Paste sanitised notes into a
private conversation with the skill available.

## Output

- **Plan (default):** a summary, phased plan, risks and next action. HTML plans
  use the bundled template. The plan remains readable when a browser or preview
  cannot use local storage; the page tells you when checklist changes and notes
  are session-only and will not be saved. Persistence is scoped to a
  plan ID and the browser’s storage context. Older title-keyed notes are not
  automatically imported; keep the original plan if you need those notes.
- **Short professional summary:** one brief paragraph on what was checked and
  what came out of it, with key evidence or unknowns when useful.
- **Internal security brief:** the decision needed, status, owner, next update,
  known impact, gaps, and fix acceptance. Unknown fields stay unknown.
- **Private disclosure draft:** scope, summary, observed evidence, impact and
  open items. Possible impact is kept separate from observed impact. Nothing
  is submitted.

See the [fictional example in both writing formats](assets/notes-to-draft-example.md).

## Installation

See the repository root `README.md`.
