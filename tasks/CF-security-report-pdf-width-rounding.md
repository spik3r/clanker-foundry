---
id: CF-security-report-pdf
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Preserve PDF table placement across native architectures

## Implementation claim

Fix only the report PDF table width calculation's intermediate rounding and add a focused test for three independently observed synthetic progress-page header positions. Native amd64 and arm64 default Go builds differed by hundredths of a point before the fix; keep existing page geometry, font, centered alignment and bundle/manifest contract. No dependency, schema, workflow, report destination or deployment changes.
