---
id: CF-foundry-evidence-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Bind review receipts to the candidate and verified evidence

**Priority P0 · Size M.** Part of the [security and GitOps plan](../docs/security-gitops-pipeline-plan.md).
The trusted CI adapter uses [isolated replay](CF-foundry-replay-v1-isolated-ci.md).

Start with the [existing receipt verifier](../docs/consumer-pipeline-gates.md#reject-a-passing-receipt-from-the-wrong-build).
Define a thin versioned record and verifier for actual stage observations:
consumer repository and tested revision, head and base as applicable, Foundry
revision, executable and actual toolchain identities, input, manifest, suite,
policy and built artifact digests, plus outcome and evidence source. Record
expected identity separately from the observed packet. Keep the generator
manifest as the file inventory. Project verified stage results into the existing
[review renderer input](../modeling/lifecycle/revisionreview/README.md#offline-acceptance-review).

Acceptance:

- Matching bytes and independent identity expectations pass the offline check.
  A mismatched declared producer, head, base, tested tree, executable,
  artifact, policy or suite is refused even when the recorded behaviour passed.
- A skipped or missing stage cannot count as passing. Keep stage execution
  outcomes, evidence authentication and the policy verdict separately
  inspectable. Refuse duplicate, unsupported and inconsistent stage records.
- The offline verifier labels unsigned receipts as unauthenticated. If the
  consumer later adopts authenticated promotion, add refusal fixtures with
  wrong signer, workflow, subject, source revision and stale policy evidence.

Scope the first implementation to typed offline receipts and a consumer threat
model. Treat platform signing and promotion as a separately reviewed adoption.

## Implementation claim

Byte is preparing only the offline evidence receipt design and synthetic acceptance fixture. No runtime schema, maintained parser, renderer, CI/check setting, authentication or promotion implementation is claimed.

The [offline receipt review proposal](../docs/offline-stage-receipts.md) and its
synthetic cases exercise the decision boundaries before runtime implementation.
