---
id: CF-vuln-component-v1
status: proposed
repositories: [spik3r/clanker-foundry]
---

# Correlate component inventory and scoped VEX statements

**Priority P2 · Size M.** Depends on [snapshots](CF-vuln-snapshot-v1-dependency-evidence.md)
and [receipts](CF-foundry-evidence-v1-review-receipts.md). Start when a consumer
needs artifact-level evidence. See the [security and GitOps plan](../docs/security-gitops-pipeline-plan.md).

Start with a pinned [CycloneDX JSON subset](https://cyclonedx.org/specification/overview/)
for an artifact SBOM and VEX assertions. Bind the SBOM and VEX scope to the
verified artifact digest. Resolve document-local component references to
exact ecosystem, package and version identities. Carry statement issuer,
justification, time and scope into the evidence model. Keep conflicting or
ambiguous mappings visible. Apply consumer policy to issuer verification and
acceptable evidence before any statement affects a decision.

Acceptance:

- Synthetic SBOM and VEX pairs cover exact, ambiguous and absent mappings,
  including two versions of one package and a mismatched artifact digest.
- A matching trusted statement can affect only its scoped applicability.
  Pending, stale, conflicting or untrusted statements cannot suppress a
  finding, create an exception or show verified closure.
- Parsed outputs and reports preserve evidence identity and explain unknowns.
  The adapter consumes supplied local files and never publishes inventory.
