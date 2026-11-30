---
id: CF-vuln-exception-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Evaluate scoped, expiring vulnerability exceptions

**Priority P0 · Size M.** Depends on [dependency snapshots](CF-vuln-snapshot-v1-dependency-evidence.md).
See the [security and GitOps plan](../docs/security-gitops-pipeline-plan.md).

Turn the existing [decision template](../templates/security-reporting/risk-exception.md)
into a small machine-readable contract for one consumer. Pin decisions to an
advisory, package, exact versions, service and environment. Record a restricted
decision reference, approver, approval time, expiry, compensating control,
fallback and policy version. Supply the evaluation clock explicitly. Verify
approval using the consumer's protected review or trusted approval record.
Keep the decision algorithm in the reviewed Go adapter. Use
[json-boolean/v1](../modeling/jsonvalidator/PROFILE.md) for the Go and TypeScript
predicates that validate the decoded gate summary shape.

Acceptance:

- Separately reviewed literals cover valid, requested, declined, superseded,
  expired, unauthorized, unmatched and conflicting decisions.
- An exception becomes inactive exactly at expiry, or earlier when scope or a
  required compensating control changes. Unknown control state gives no waiver.
- An exception affects only its matching policy decision. The original finding
  remains visible and closure requires its own verified evidence.
- The same inputs and UTC clock produce stable verdicts and reason codes.
  The independent Go and TypeScript cases agree on admitted and refused
  summary shapes.

## Implementation claim

Document and test one synthetic offline exception replay. Evaluate exact advisory/package/service/environment scope, an independently supplied selected authority record, fixed clock, and current exact control evidence. Never mutate a finding or promote. This slice is not the maintained Go policy adapter, authenticated authority, production CI gate or Go/TypeScript parity.
