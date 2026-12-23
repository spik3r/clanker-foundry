---
id: CF-dashboard-authoring-skill-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Add a discoverable dashboard and chart authoring skill

## Implementation claim

Byte owns only two new skill files:
`skills/dashboard-authoring/SKILL.md` and
`skills/dashboard-authoring/README.md`, this canonical task record, and
its own new immutable Project Memory source/events.

Define a self-contained agent procedure for choosing an existing reviewed
dashboard/v1 model or the existing dashboard data-binding path, using labelled
source data and checking chart semantics, formats and visual readability.
Use the existing profile registry, profile docs and supported diagramgen
validate/generate/check, bind and tesserae-view commands. Distinguish a
numerical chart from a relationship diagram, native static HTML from a Solid
host component, and source/semantic checking from artifact drift. Do not invent
missing values or unsupported chart types. Record limits, exact toolchain and
tests not run. The skill must be usable through existing project-local or
personal skill links, without requiring other installed skills.

Keep the active catalog/quickstart/diagram skill claims, all existing skill
files, generators, model profiles, schemas, generated artifacts, installers,
workflows, dependencies and consumer repositories unchanged. Do not install
global files, publish outputs or deploy.

Test the new README's actual documented local command against fictional stock
data in a disposable directory using pinned Go 1.27.4 if available. Independently
check selected row and chart semantics; test a wrong widget kind and stale
model/output refusal. Run pack validation and committed Project Memory
validation. If a prerequisite or visual/client test is unavailable, report
that limit without a substitute success claim. Normal publication as a narrow
PR follows independent review; merge is outside this claim.
