---
id: CF-security-report-bootstrap
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Stop the report walkthrough at the first failed command

## Implementation claim

Change only the opening report generation block and its adjacent prerequisite
in `modeling/diagram/SECURITY-REPORT.md`. Keep REPORTS in the calling shell
for the later freshness exercise. Return the first build, generate or check
failure without continuing to the next sample.

Check the old and new snippets on disposable stand-ins and replay both
fictional report bundles plus the unchanged freshness exercise with Go
1.27.4. Preserve the remaining guide, examples, renderer and schemas. No
real reports, publishing, rollout or deployment.
