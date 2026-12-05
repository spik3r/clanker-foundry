---
id: CF-report-markdown-marker
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Preserve standalone ordered markers as report text

## Implementation claim

Change only the Markdown literal helper in
`modeling/diagram/securityreport/render.go` and a focused regression in
`modeling/diagram/securityreport/report_test.go`. Keep bare numeric period
and parenthesis markers literal when GFM renders a reviewed paragraph.

Record failing then passing tests, parse both generated Markdown versions
with pinned Pandoc, and compare stock and non-Markdown bytes. Preserve all
models, other renderers and output contracts. Use fictional inputs only; no
consumer, browser, release or deployment.
