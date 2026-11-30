---
id: CF-vuln-closure-v1
status: proposed
repositories: [spik3r/clanker-foundry]
---

# Derive scoped verification and remediation reports

**Priority P1 · Size M.** Depends on [read-only reconciliation](CF-gitops-reconcile-v1-observation-diff.md)
and [receipts](CF-foundry-evidence-v1-review-receipts.md).
See the [security and GitOps plan](../docs/security-gitops-pipeline-plan.md).

Define the minimum verification record that binds a finding, environment,
observed deployed digest and separately reviewed acceptance result. Require
artifact-scoped evidence that the affected package and version are absent
or documented as inapplicable. Project pending verification, verified closure,
unknown current status and recurrence into [fix verification](../templates/security-reporting/fix-verification.md) and
the existing [dashboard binding](../modeling/diagram/REPORT-BINDING.md).
Use explicit audience field allowlists for emitted rows and counts.

Acceptance:

- Merged fixes, wrong-environment observations, failed suites and absent or
  stale receipts cannot yield a verified closure for the target.
- A closure requires a fresh matching observation and specific evidence for
  the same artifact. A matching deployment with only a generic passing suite
  stays pending. A later stale observation leaves current status unknown.
  A verified rollback to an affected digest reopens its scope and preserves
  historical verification.
- Report inputs distinguish no measurement from a measured zero. Unapproved
  fields, scanner messages, identifying paths and raw evidence are absent
  from shared projections and error output.
