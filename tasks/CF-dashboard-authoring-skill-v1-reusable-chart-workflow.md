---
id: CF-dashboard-authoring-skill-v1
status: completed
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

## Integration closeout claim

Owner: Byte. Record only the merged bounded implementation from PR #287 as completed in this canonical task record. Preserve every original claim, source snapshot and event. Before changing status, verify the sole complete frontier `1c1c1332-5b1f-43f3-89e1-b5752885aad8`, exact PR head `763c35011c0c71d7b845e8871fa2570bd34147af`, merge `1eeeaca404dba288d9ea2d4a39f1a1e32f057855` as an ancestor of current main, and the completion snapshot's 3 maintained path blobs and modes still matching current main. Require successful exact-head PR and postmerge workflow receipts. This metadata-only claim changes only this task record and its own append-only Project Memory source and events. It does not modify the product, existing tests, ownership of other tasks, installation, publication or deployment. It does not close any parent acceptance or confer release authority.

## Integration closeout

[PR #287](https://github.com/spik3r/clanker-foundry/pull/287) merged as `1eeeaca404dba288d9ea2d4a39f1a1e32f057855`, with exact reviewed head `763c35011c0c71d7b845e8871fa2570bd34147af`. Original complete event `1c1c1332-5b1f-43f3-89e1-b5752885aad8` (run `ab12cb95-7b91-4c27-9d0f-2e48b1403833`, source revision `b1a2609d5747bdec6ffd459695313fe0e0a03b58`) is retained. The merge is an ancestor of main and all 3 completion snapshot path blobs and modes were independently rechecked against current main before closeout. Exact PR-head and merge-push workflow counts were 10/10 and 10/10 successful, respectively (PR: validate 51455772506, project-memory-conformance 51455772357; push: project-memory-conformance 51456685759, validate 51456685924).

The approved stock native chart recipe, semantic checks, unsupported-input and stale-output negatives, two fictional binding periods, and disposable project-link checks are recorded in the original completion. Client activation and visual/browser review were not qualified. This closeout changes task metadata only; no new product verification or release is claimed.
