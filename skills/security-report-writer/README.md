# Security Report Writer

The Word and PDF masters use the same typography, table styles and page numbers.
Markdown keeps the same headings and tables. Copy a Word or Markdown master for
each report. Use the matching PDF as a layout reference and export a completed
Word copy for a shareable PDF.

| Report | Word | Markdown | PDF |
| --- | --- | --- | --- |
| Dependency vulnerability progress | [Word](assets/dependency-progress-report.docx) | [Markdown](assets/dependency-progress-report.md) | [PDF](assets/dependency-progress-report.pdf) |
| Individual vulnerability finding | [Word](assets/vulnerability-report.docx) | [Markdown](assets/vulnerability-report.md) | [PDF](assets/vulnerability-report.pdf) |

## Use with Codex

In a Foundry checkout, point Codex at `skills/security-report-writer/SKILL.md`.
If you [install the skill](../../docs/getting-started.md), you can tag
`$security-report-writer` directly. Attach the source notes or point Codex at
their approved private location.

> Use $security-report-writer to create this week’s dependency vulnerability
> progress report in Word and PDF for engineering and security leads. Use the attached
> snapshot. If I have also supplied a prior snapshot, compare counts wherever
> coverage and counting rules match.

> Use $security-report-writer to create a Markdown vulnerability report for the
> application owner from these observations and evidence references.

For repeatable generation, give Foundry one reviewed JSON model per report. The
[security report profile](../../modeling/diagram/SECURITY-REPORT.md) generates
Word, Markdown and PDF together and works with `foundrygen plan`, `generate` and `check`.
