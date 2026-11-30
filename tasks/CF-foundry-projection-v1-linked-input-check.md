---
id: CF-foundry-projection-v1
status: proposed
repositories: [spik3r/clanker-foundry]
---

# Detect stale materialized models before checking generated output

**Priority P1 · Size S.** Start after a maintained
[report projection](CF-vuln-closure-v1-verification-and-reporting.md) proves
the need. See the [security and GitOps plan](../docs/security-gitops-pipeline-plan.md).

Pilot one declarative relationship between source, template, payload and
materialized model. Reuse [diagramgen bind](../modeling/diagram/REPORT-BINDING.md)
with a reviewed adapter that recomputes in scratch and compares bytes before
the existing [foundrygen check](../modeling/foundrygen/README.md). Record the
source and projection digests in the receipt. Generalize the project file
only after a second maintained projection needs the same relationship.
Consider a fixed GitOps projection for that second consumer need. From a
reviewed target and immutable digest, render the consumer's existing declaration
for one target in scratch and compare it with the checked-in declaration.
[Read-only reconciliation](CF-gitops-reconcile-v1-observation-diff.md) still
compares reviewed intent with a separate deployment observation.

Acceptance:

- A changed template or payload fails the source-to-model check even when the
  old model and outputs still match. A refreshed model plus fresh output passes.
- A stale template pin, malformed payload, unknown projection or path outside
  the declared root fails with a stable reason. Check writes only to scratch.
- The proposed declaration accepts a fixed adapter and typed file references.
  Candidate-authored commands and unbounded dependencies are refused.
- For the optional GitOps projection, a changed reviewed digest leaves the
  old declaration stale and identifies the expected and recorded digest in
  a stable diff. Updating the declaration passes. An undeclared target
  refuses. The check has no apply or publish operation.
