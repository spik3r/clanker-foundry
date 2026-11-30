---
id: CF-gitops-reconcile-v1
status: proposed
repositories: [spik3r/clanker-foundry]
---

# Compare Git desired state with observed artifact identity

**Priority P1 · Size M.** Depends on the [shadow check](CF-gitops-security-gate-v1-shadow-check.md)
and its [receipt contract](CF-foundry-evidence-v1-review-receipts.md).
See the [security and GitOps plan](../docs/security-gitops-pipeline-plan.md).

Add a deterministic, read-only diff for one target. Compare a desired Git
revision and immutable artifact digest with an observation from a trusted
collector. Bind both to the same repository, environment and target.
Emit a stable distinction between in sync, out of sync, and unknown. Retain
the input identities and observed time. For a reviewed-fix claim, verify
the source-revision-to-artifact binding separately. Define ordering with a
collector-issued sequence or equivalent authoritative version per target.
Conflicting observations at the same ordering position yield unknown.
Feed the result to the existing consumer acceptance and evidence flow.

Acceptance:

- Exercise matching, stale, missing, unknown-target, different-digest and
  conflicting/out-of-order observations. An older event cannot replace a
  newer accepted observation for the same target. A deployment may match
  the desired digest while its source binding remains unverified.
- A desired-state revert is a new candidate and retains its own review
  identity. Reevaluate artifact eligibility with current policy and evidence.
- The offline diff changes neither Git nor an environment. Pilot it with
  fixture snapshots before evaluating a consumer-owned pull controller.
