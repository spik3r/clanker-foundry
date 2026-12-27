---
id: CF-lifecycle-criteria-conformance-v1
status: in-progress
owner: Byte (Foundry coordinator delegation)
repositories: [spik3r/clanker-foundry]
depends_on: [CF-adapter-conformance-v1]
---

# Check acceptance criteria order and multiplicity in lifecycle adapters

## Implementation claim

Use one unsorted acceptance-criteria probe with a repeated entry. Prove the
adapter conformance helper rejects sorting and deduplication independently
in ToTask, FromTask and the task nested in FromResult. Verify the faithful
external consumer and keep refusal checks and frozen replay intact.

Scope: `modeling/lifecycle/adapterconformance/conformance.go`,
`modeling/lifecycle/adapterconformance/conformance_test.go`,
`modeling/lifecycle/adapterconformance/README.md`, this task, and its new
immutable Project Memory source and events. Reducers, generators, schemas,
frozen fixtures, consumer source and UI are outside this change.
