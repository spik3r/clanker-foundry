---
id: CF-review-consumer-observation-labels-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Label consumer-reported observations in offline Foundry review

## Implementation claim

Clarify the trust boundary of the existing offline `foundryreview` consumer
packet. Label caller-reported results and explain which external artefacts
and verdicts the renderer does not independently verify. Document how to
repeat the byte-identity and runtime checks outside the renderer. Add focused
tests for reported outcomes, refusal of invalid bindings and the native path.

Scope: this task record, `modeling/lifecycle/cmd/foundryreview/main.go`,
`modeling/lifecycle/cmd/foundryreview/main_test.go` and
`modeling/lifecycle/revisionreview/README.md`. Keep the v1 packet and validation
unchanged, preserve the native tutorial, and do not expose raw log URLs,
add new generators or implement a policy projection.
