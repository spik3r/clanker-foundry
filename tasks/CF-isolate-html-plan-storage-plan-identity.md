---
id: CF-isolate-html-plan-storage
category: skills
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
depends_on: []
credentials: GitHub repository write access for pull requests
---

# Isolate optional HTML plan persistence

## Implementation claim

Scope: the braindump-distiller README, skill instructions and standalone HTML
template. Assign a fresh opaque per-plan ID at authoring; preserve it only on
explicit regeneration of the same plan. Isolate browser persistence by plan ID,
decline ambiguous title-keyed migration and retain a session-only fallback.
Validate using fictional local inputs only. Do not change storage permissions,
report generation, workflow configuration, or deployment.
