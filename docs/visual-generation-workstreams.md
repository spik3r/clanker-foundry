# Visual generation workstreams

Four agent workstreams for polishing the Foundry pipeline without building
parallel renderers or losing the reviewed model as the source of truth.
These are assignments to plan and qualify bounded changes, not implementation
claims, reservations, or authority to bypass review.

## Start here

Give an agent this simple instruction:
```text
Start by reading docs/visual-generation-workstreams.md. Take workstream N,
where N is 1, 2, 3 or 4. Read the repository's AGENTS.md, inspect the current
main, claims and open PRs, then coordinate a bounded claim for your first slice.
Follow the shared sequencing and your selected prompt below.
```

Workstreams 1–3 may review and plan in parallel. Start implementation only after
each exact file scope is approved and overlapping claims are resolved. Agent 4
can do a read-only baseline of existing outputs now; it must not implement or
repin shared dependencies until the relevant workstream 1–3 PRs have merged and
their exact post-merge checks have passed. Integrate one reviewed slice at a
time. A missing or blocked predecessor is a reported hold, not a reason to
duplicate its functionality or quietly change the plan.

The four prompts below are standalone copyable assignments. “Own” means the
intended responsibility of a future bounded task, not authority granted by this
file. Existing task owners keep their claims. In Foundry, follow
[AGENTS.md](../AGENTS.md) and [Project Memory](../skills/project-memory/SKILL.md):
read the real canonical claim, coordinate exact writable files and an explicit
handoff for overlap, commit the reviewed source, register it and record a
genuine v2 start before maintained edits; record actual checks and completion
against the committed base. Follow the target repo's rules too. Use separate
branches/worktrees and independent review. Keep local and hosted evidence
distinct and merge only through the ordinary gate. No personal installs,
deployment or publication is in scope.

## Starting point and shared boundaries

The 24 December 2026 baseline is a reference, not an instruction to pin new
dependencies or assume the branches have not advanced:

- Foundry [PR #294](https://github.com/spik3r/clanker-foundry/pull/294),
  merged as [532398b2](https://github.com/spik3r/clanker-foundry/commit/532398b22d6379354c39c60a68d6053bb2bc32aa):
  checked bar and line chart handoffs with one PNG and its adjacent exact editable
  native table, separate receipt versions, same reviewed tools for comparisons.
  Exact head and merge-push workflows were 11/11 green each. Do not silently
  expand the supported one-widget/one-figure route or change existing bar receipts.
- Tesserae [PR #117](https://github.com/spik3r/tesserae/pull/117),
  merged as [dc213003](https://github.com/spik3r/tesserae/commit/dc213003c107b24dafc8ceeb6e621f9a80ab7090):
  includes the preceding actual-size preview and chart label improvements,
  then line legend improvements. Reusable HTML and adapter presentation belongs
  here, not in Foundry. Use the qualified renderer revision from the applicable
  Foundry handoff; a later upgrade needs explicit consumer requalification.
- Flexgo comparison baseline [ca409359](https://github.com/spik3r/flexgo/commit/ca4093593220e051fee8e2b67c9320be6d3019a4).
  Its reusable terminal UI/layout belongs in Flexgo. Workstream 4 reads
  established producer/consumer contracts and uses reviewed integration pins,
  not an unreviewed replacement.

Review the existing [generation examples](generation-examples.md),
[model-driven pipeline](model-driven-pipeline.md),
[current workflow](model-driven-current-workflow.md) and
[consumer gates](consumer-pipeline-gates.md) before proposing new models or
generators. Recheck actual main and task ownership at assignment time. Existing
documentation contributor claims reserve parts of the documentation-pipeline
renderer, its tests and README; existing chart/discovery claims cover the
checked-chart guide and selected skill wording. Obtain a path-limited handoff
or confirmed completion before touching any reserved path. These workstreams
do not claim any of those files.

Use fictional or supplied, reviewed and redacted source material only.
Independently author acceptance before output. Show where source/model facts,
native output, and any visual/manual assurance differ. Disclose unavailable
tools and tests rather than asserting client discovery, viewer qualification,
portable byte equality, Google Docs import or accessibility conformance.

## Workstream 1 — Skill UX and onboarding

Starting files: [skills catalogue](skills.md), [QuickStart](../quickstart.md),
[standalone installation](standalone-skills.md),
[diagram-authoring](../skills/diagram-authoring/SKILL.md),
[dashboard-authoring](../skills/dashboard-authoring/SKILL.md) and
[security-report-writer](../skills/security-report-writer/SKILL.md).

```text
Repo: spik3r/clanker-foundry. Own the skill discovery and onboarding experience, not generator internals or report rendering.

Review docs/skills.md, diagram-authoring, dashboard-authoring, security-report-writer, the QuickStart and standalone installer. Fix catalogue omissions and clarify triggers, supported profiles, when to use which skill, inputs, commands, review and verification. Check existing claims first; obtain a narrow owner handoff for reserved files rather than overwriting them. Keep the standalone path usable without Stow or personal dotfiles.

Acceptance: every included skill appears exactly once with a valid link; an ordinary user can install selected skills in fresh disposable Codex and Claude projects and discover them in actual new sessions. Use fictional requests for UML, BPMN, a chart and a report, confirm correct routing and run the relevant native validate/generate/check commands. Record what genuinely ran. Preserve existing installer compatibility; no UI renderer or documentation-pipeline implementation changes.

Deliver bounded PR(s), tests and a short first-use guide. Pull latest main, respect task claims, and have an independent agent review before merge.
```

## Workstream 2 — Professional document and report output

Starting files: [documentation pipeline](../skills/documentation-pipeline/README.md),
[security-report generator](../modeling/diagram/SECURITY-REPORT.md),
[checked figure](../skills/documentation-pipeline/figure-handoff.md) and
[checked chart](../skills/documentation-pipeline/chart-handoff.md) handoffs.
Start with an isolated clean-converter-data recipe; separately decide whether
an explicit, reviewed Word reference option is useful. Do not infer that a
checked PNG/table also checks Word page layout.

```text
Repo: spik3r/clanker-foundry. Own native document/report generation and page layout. Start with skills/documentation-pipeline and the existing security-report generator; inspect and reconcile its active claims before editing. Do not touch skill catalogue/installer, chart handoff or Tesserae UI.

Make recurring reports reliable on other machines. First fix/document converter reproducibility: Pandoc 3.14 may silently read a user's reference.docx, changing margins despite identical data. Establish a clean default/reproducible recipe; evaluate explicit reviewed house-style templates separately without changing existing defaults silently. Then qualify A4/Letter, repeating table headers, page/section breaks, wide tables, landscape figures, headings, readable typography and true editable Word tables. Reuse upstream converter capabilities rather than a second renderer. Only add model fields when there is a proven constraint and a backwards-compatible plan.

Acceptance: build fictional short and multi-page progress reports and a supplied-findings report in supported formats. Inspect actual PDF page geometry and Word XML/native media/table/caption/alt; replay clean→synthetic reference→clean; prove data stays exact and no truncated values, missing rows or stranded headings. Verify previous outputs remain compatible. No claim of Google Docs import unless actually tested.

Deliver scoped PRs and documented reproducible fixtures. Independent review and CI required.
```

## Workstream 3 — Tesserae visual review and presentation

Starting files: [Tesserae visual views](https://github.com/spik3r/tesserae/blob/dc213003c107b24dafc8ceeb6e621f9a80ab7090/docs/visual-views.md)
and the [Foundry consumer handoff](../modeling/diagram/TESSERAE.md).

```text
Repo: spik3r/tesserae. Own reusable chart and diagram review UX and accessibility. Foundry is a read-only consumer while this work is underway. Start with docs/visual-views.md and existing HTML/React/Solid contracts; do not create another renderer or visual model.

Review the just-merged actual-size previews and chart legend/label fixes. Improve the remaining high-impact gaps: keyboard-friendly fit/full-size navigation, diagram relationship/sequence inspection from existing model data, meaningful accessible descriptions, readable graph units/labels, long names, narrow layouts, and print behavior. Prefer native HTML/CSS where possible; if a feature cannot be represented by the current view contract, propose the smallest backward-compatible boundary and get it reviewed first, rather than guessing semantics.

Acceptance: render representative flowchart, BPMN, UML class/sequence, architecture, bar and line views at 320/600/1024px, light/dark, print, and keyboard-only. Verify relationships, labels, legends and exact values against source with independent controls; demonstrate a real mutation fails, check React/Solid parity where those adapters actually support the component, and preserve existing fixture behavior. No silent repinning or duplicated UI in Foundry.

Submit logical PR slices with screenshots/native browser evidence and Node 22/24 CI. Independent review before merge.
```

## Workstream 4 — Complete consumer pilot and integration acceptance

Starting files: [generation examples](generation-examples.md),
[consumer gates](consumer-pipeline-gates.md),
[model-driven pipeline](model-driven-pipeline.md),
[checked figure](../skills/documentation-pipeline/figure-handoff.md),
[checked chart](../skills/documentation-pipeline/chart-handoff.md),
[Tesserae](https://github.com/spik3r/tesserae) and
[Flexgo](https://github.com/spik3r/flexgo). Baseline only until the dependency
gate in Start here is satisfied.

```text
Repo: spik3r/clanker-foundry; read Tesserae and Flexgo as pinned producer/consumer dependencies. Own a new isolated example/acceptance directory and its own task record, not shared renderers, skills, QuickStart or existing claimed examples.

Build a realistic fictional weekly engineering progress pack from reviewed source inputs: initial brain dump → proposed model and BDD scenarios → visual model/acceptance review → approved deterministic outputs. Generate an architecture/process diagram, an operational dashboard and a concise progress report using current existing profiles and checked handoffs. Use the same authored data/model for each corresponding projection, with explicit source bindings across domains. Do not introduce competing models, duplicate renderers or infer unsupported values. Demonstrate a second reporting period using the same template; identify remaining seams if multi-figure delivery is unsupported rather than faking it.

Acceptance: fresh checkout and pinned tools, native validate/generate/check, actual HTML and Word/PDF inspection, independent acceptance authored before output, and deliberate data/label/relationship regression that fails. Reproduce the pack from another clean machine and prove stale output or mismatched source is rejected. Record tool versions, hashes, commands, model review, operator steps and limits. Keep synthetic data only, no live deployment.

Baseline now, integrate agents 1–3 once their exact PRs merge. Deliver a minimal runnable example and acceptance PR, not another broad architecture proposal.
```
