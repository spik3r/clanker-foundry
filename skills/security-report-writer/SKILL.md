---
name: security-report-writer
description: Create a consistently styled Word, Markdown or PDF report for dependency vulnerability remediation progress or an individual vulnerability finding from existing evidence. Excludes vulnerability testing, reproduction and report submission.
---

# Security Report Writer

## Choose a master and format

| Report | Word | Markdown | PDF layout |
| --- | --- | --- | --- |
| Dependency vulnerability progress | [Editable master](assets/dependency-progress-report.docx) | [Template](assets/dependency-progress-report.md) | [Reference](assets/dependency-progress-report.pdf) |
| Individual vulnerability finding | [Editable master](assets/vulnerability-report.docx) | [Template](assets/vulnerability-report.md) | [Reference](assets/vulnerability-report.pdf) |

Use the format the user requests and default to Word. In a Foundry checkout, a
reviewed `security-report/v1` model generates Word, Markdown and PDF together
with `diagramgen generate MODEL OUT`. For reports drafted from notes, copy the
appropriate template and replace its bracketed prompts. For a PDF from notes,
fill the Word master and export it to PDF.

Use the master's headings and table structure in every format. In Word, keep
the built-in Title and Heading 1 styles, table treatments and page numbers.
Copy a styled row to add entries and repeat the header if a table continues on
another page. Start with the finding or status on the first page. Add lengthy
registers or evidence indexes in an appendix or link to an approved private record.

## Fill the report

Lead with what changed or what was observed, why it matters and the action
needed. Use only supplied facts and sources you have been authorised to read.
Label missing material facts plainly, for example “Not assessed” or “Owner
unassigned”. Remove unused optional rows, prompts and headings before delivery.

### Dependency vulnerability progress

- Record the reporting period, scope, reporting owner and status. Use the
  current reviewed snapshot for current counts. Add priority counts only when
  the source supplies them.
- Compare only like-for-like counts. If coverage or counting rules changed,
  explain the difference and leave the affected change cells as “Not comparable”.
  With one snapshot, remove the Previous and Change columns and keep the table
  the same overall width. A measured zero and an unavailable count have
  different meanings.
- Keep verified closures distinct from fixes awaiting verification. Surface open
  priority work, accepted deferrals and blockers when they affect the next
  decision. Record the owner and due date where known. Point each source link at
  the specific snapshot or register used.

### Vulnerability report

- Name the affected control or feature and record the known environment and
  observation date. Describe expected and observed behaviour in plain language.
  Give each material observation a short evidence ID and a restricted reference.
- Separate confirmed impact, potential impact and unknown scope. Give the basis
  for any stated severity or use “Pending triage”. Keep findings about data
  exposure bounded to what the evidence actually shows.
- State the proposed control change, the safe result that would verify the fix
  and the remediation owner or target date where known. Record completed
  verification only when a supplied record supports it.
- Include only redacted evidence details needed for the intended reader.
  Reference restricted records for supporting material. If the reader needs a
  supplied, redacted screenshot in the report, place it in an appendix and caption it
  with the evidence ID and what it shows. Keep raw sensitive data, payloads and
  procedural reproduction details out of the Word report.

## Deliver a checked copy

Deliver the requested formats as chat attachments or to the private path the user names.
Keep completed reports out of the template repository. Review headings, prompts,
evidence links and claims against the source. When delivering several formats,
check that the same facts and section order carry through. Review Markdown
headings, tables and links. Render Word and PDF and inspect every page for split
rows, clipped text, stranded headings and unnecessary gaps. Report any layout
verification you could not do.
