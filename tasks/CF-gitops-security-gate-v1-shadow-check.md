---
id: CF-gitops-security-gate-v1
status: proposed
repositories: [spik3r/clanker-foundry]
---

# Pilot an advisory GitOps security check on pull requests

**Priority P0 · Size M.** Depends on [snapshots](CF-vuln-snapshot-v1-dependency-evidence.md),
[exceptions](CF-vuln-exception-v1-policy-decisions.md),
[receipts](CF-foundry-evidence-v1-review-receipts.md) and
[isolated replay](CF-foundry-replay-v1-isolated-ci.md).
See the [security and GitOps plan](../docs/security-gitops-pipeline-plan.md).

Wire one consumer-approved, read-only CI check. Feed the exact candidate, a
compatible baseline and protected policy into the reviewed evaluator. Report
new and regressed findings, accepted baseline debt, active or expired
exceptions and coverage gaps as structured results. Emit pass, block,
indeterminate or evaluation error with safe reason codes. Project a small PR
summary from these results.

Acceptance:

- Scanner failure, stale evidence and unavailable baseline never show as
  pass; model refusal and artifact drift are reported at the right stage.
- Fork and in-repository fixtures resolve workflow, scanner configuration,
  Foundry pin, policy, approved exceptions and suite from protected inputs.
  Exercise a candidate changing those inputs. Evaluate the actual merge
  candidate and bind its receipt to queue identity if merge queues apply.
- An evaluator process failure leaves a missing or error stage visible.
  A publisher may summarize only verified, audience-approved fields and
  runs separately from candidate evaluation.
- Two operators observe the same outcomes across the pilot's clean and adverse
  cases, with no restricted fields in visible logs or artifacts.

The pilot reports decisions in shadow mode. Required checks, merge permissions
and promotion need a separate consumer decision.
