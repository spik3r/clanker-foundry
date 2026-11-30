# Model-driven vulnerability management and GitOps

Reviewed GitHub `main` at `c6b2feec0fa5328b08162e3b4f3c269d72c79d25`
on 30 November 2026. The proposed consumer trial would let a maintainer
review a dependency fix, see which evidence supports the decision, and follow
the fix to a verified artifact in one environment.

## What main already provides

| Existing capability | Remaining work for this use case |
| --- | --- |
| `foundrygen` compares the project-declared Foundry pin with the selected checkout's HEAD and checks cleanliness under `modeling/`. It drives `plan`, `generate` and `check`. The manifest binds the canonical model and output files. Its toolchain field names the qualified version. [Project CLI](../modeling/foundrygen/README.md), [generator contract](../modeling/CONTRACT.md) | Record which consumer candidate, producer revision, executable and evidence were actually checked. Keep the manifest and CLI exit semantics intact. |
| The CLI builds generators with `GOWORK=off` and read-only module mode. Other Go settings are inherited at build time. Generator processes have an empty environment and a timeout. The contract relies on review for I/O isolation. [Build and invocation](../modeling/foundrygen/exec.go), [pipeline CI](../.github/workflows/generator-pipeline.yml) | Qualify an isolated CI execution path that fixes toolchain and dependency inputs, separates provisioning from replay, and leaves the candidate workspace untouched during a check. |
| The consumer guide separates model, artefact and behaviour checks. It already shows how to refuse an older build receipt using an independently prepared SHA-256 inventory. [Consumer gates](consumer-pipeline-gates.md) | Bind typed stage observations to independent expectations. The existing `foundry-review-evidence/v1` renderer can present those results. Its input carries caller-reported observations. [Offline review renderer](../modeling/lifecycle/revisionreview/README.md#offline-acceptance-review) |
| The security templates distinguish restricted intake, time-limited exceptions and verification. The fictional weekly dashboard carries reviewer-supplied counts and distinguishes an unknown count from zero. [Security reporting kit](../templates/security-reporting/README.md), [remediation example](../modeling/diagram/examples/remediation/README.md) | Add a small typed dependency-evidence model, scoped and expiring decisions, and a report derived from reviewed evidence. |
| `diagramgen bind` verifies a template/payload pair and emits a standalone model. `foundrygen check` checks the materialized model and generated output. The binding guide describes the remaining source-to-model check. [Report binding](../modeling/diagram/REPORT-BINDING.md#shared-ui-boundary) | Recompute and compare declared projections when a consumer adopts this path. Catch a changed source whose stale materialized model still passes drift checks. |
| Mement0rq exercises generation plus independent browser checks. The runtime shadow package exposes a pure evaluator for hypothetical task transitions. [Current direction](current-direction.md), [shadow package](consumer-shadow-v1.md) | Pilot the security decision on its own terms with one named consumer and keep task scheduling outside the design. |

## Proposed design

Use one consumer-owned Git repository, one lockfile format and one versioned
export from an existing dependency scanner. Start with a synthetic npm
`package-lock.json`, a collector record and an OSV-Scanner JSON fixture for a
pinned release. The first policy covers new or regressed dependency findings at
or above a consumer-defined severity threshold, with a scoped temporary
exception. The collector interprets the pinned scanner's exit codes and verifies
coverage before classifying an empty result. The consumer records its severity
bands and evidence-age limits in reviewed policy. Choose a maintained consumer
and acceptance owner after the synthetic replay is reproducible. [OSV-Scanner output](https://google.github.io/osv-scanner/output/)

| Input | Authority and handling |
| --- | --- |
| Desired state | Reviewed consumer Git holds policy, exception decisions and the target environment's desired artifact digest. Use a full commit and a repository identity verified against independently configured expectations. Commit restricted decision records only to authorized storage. |
| Candidate and baseline | Record the exact tested commit and tree. For a merge queue include its tested integration commit, protected base and constituent heads or equivalent queue identity. Compare with that protected base using the same effective policy, scanner and advisory database snapshot, intended scan scope, and evaluation time for the pilot. |
| Observations | A trusted collector supplies scan status, covered inputs, tool, configuration and database identities, evidence digests and UTC timestamps. Its protected scan configuration fixes scope and suppression rules. A deployed-state collector records the target and observed immutable digest with its own timestamp. Store raw data under the consumer's access and retention policy. |
| Projections | Deterministic adapters normalize supplied inputs and project policy facts, verdicts and deliberate report fields. Authoring schemas and semantic validators share fixture expectations. Version their input/output boundaries and refuse unsupported versions and ambiguous records. |
| Decisions | The protected base's effective policy evaluates the candidate. Proposed policy and exception changes appear as separate review items. A newly proposed exception becomes eligible after an independently authorized decision is merged and the check is rerun. The consumer owner names the approvers for policy, exceptions and promotion. |
| Evidence and presentation | The verifier compares receipts against independently established candidate, generator, policy and suite identities. Stage status records observed execution. Evidence verification records identity and trust. The verdict records policy. Reports allowlist fields per audience, including any approved evidence references. Restricted references, digests, raw diagnostics and inventory stay in the authorized view. |

Use a bounded Go adapter for input verification, ecosystem-specific parsing,
severity comparison, UTC expiry, provenance and the four-state decision with
reason codes. Use `json-boolean/v1` to generate a strict Go and TypeScript
predicate for one independently specified normalized record, such as a closed
gate summary with an enumerated outcome. The profile validates already-decoded
JSON and cannot express timing, cross-field comparisons or reason codes. Keep
those rules in the reviewed Go adapter. Render a separate approved dashboard
model with the existing `dashboard/v1` renderer. Freeze reviewed literal
expectations before running either candidate. A new profile needs a maintained
consumer gap and independent examples of accepted and refused behavior.
[JSON predicate profile](../modeling/jsonvalidator/PROFILE.md),
[modeling registry](../modeling/README.md)

The reusable pipeline work is isolated replay, candidate-bound verification
receipts, and a checked source-to-model binding. The generated predicate and
dashboard are concrete applications of existing profiles. Snapshot collection,
exception decisions, PR integration, deployment observations, closure and
component correlation are consumer integration work. This follows the current
generator plan's typed seam for work outside a profile.
[Generator pipeline direction](generator-pipeline-plan.md#direction-changes-proposed)

### Gate decisions

- **Pass** means required checks ran on the candidate and the reviewed policy
  permits the observed result. Existing debt remains visible under a named
  baseline. Where a baseline is required, unavailable or incompatible baseline
  evidence yields an indeterminate result.
- **Block** means a reviewed policy rule rejects the candidate. A valid scoped
  exception permits only its matching finding and target until its expiry.
  Exactly at expiry it is inactive. A scope or compensating-control change
  invalidates it earlier. Keep the finding visible.
- **Indeterminate** means a required observation is absent, partial, stale,
  incompatible or unverifiable. A protected gate requires an explicit pass.
  In shadow mode participants can measure these outcomes without changing merge
  or deployment behaviour.
- **Error** identifies a failed or malformed evaluation. Preserve the cause
  separately from a policy block. Use safe diagnostics on shared runners.
  Parallel job retries use the same pinned inputs or create a new decision.

Compare underlying baseline and candidate findings before applying candidate
exceptions. Use a documented identity for advisory, ecosystem, package and
target, with exact versions in occurrences and verification. The pilot treats
a higher severity band or a newly affected occurrence within a matched finding
as a regression. A version change that leaves a dependency affected keeps the
finding open and needs evaluation against those rules. Preserve distinct
occurrences and evidence sources when deduplicating. A required comparison with
unresolved aliases or severity is indeterminate. Keep any separately
established policy violation visible even when other checks are incomplete.

### GitOps and evidence flow

1. A maintainer proposes a dependency, policy or desired-state change in Git.
   The trusted workflow resolves the expected Foundry revision, policy,
   approved exception set, scan scope and frozen suite before evaluating the
   candidate. The evaluator runs in a disposable, credential-free job, using
   the candidate as data or executing necessary behavior in isolation. Keep
   reporting writes and signing privileges in separate trusted jobs. When
   required checks are adopted, verify the producer and tested merge
   candidate again before acting on the result. [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)
2. CI provisions a reviewed toolchain and dependency set, then replays
   projection and generation without network access. Run model checks,
   `foundrygen check`, and independent behavioural literals as separate
   stages. The existing `plan` output can aid review. Stage generated changes
   in a disposable tree so a partial `generate` cannot become a promotion input.
3. The trusted CI job records evaluated source, generator and toolchain
   identities, policy and decision digests, raw and canonical model digests,
   generated manifests, evidence and literal-suite digests, and observed test
   and artifact results. Treat unsigned receipts as review records. A promotion
   decision needs authenticated provenance binding the reviewed source and
   builder to the built artifact digest, verified against independent
   expectations. Check signer and workflow identity, subject, policy and
   freshness before using any acceptance attestation for promotion.
   [SLSA artifact verification](https://slsa.dev/spec/v1.2/verifying-artifacts)
4. Promotion uses a reviewed Git change to the desired digest. Start with an
   offline comparison for one repository, immutable digest and target. Given
   matching policy and provenance, compare the reviewed desired identity with a
   fresh observation. The follow-on projection task can bind the target and
   digest to a consumer-owned declaration and report stale fields. An
   owner-reviewed pull controller can later reconcile the accepted Git state.
   Treat a revert as a new decision under current policy and evidence.
   [OpenGitOps principles](https://opengitops.dev/)
5. Verify closure against the same observed artifact digest, environment and
   finding. Independently confirm that the affected package and version are
   absent or that reviewed evidence establishes inapplicability. A generic
   passing suite or a newer lockfile leaves closure pending. Missing or stale
   observations make current status unknown while preserving the verification
   history. Later evidence that the finding returned reopens its affected
   scope. Project states into existing templates and dashboards.
   [Fix verification](../templates/security-reporting/fix-verification.md)

## Delivery order and exit criteria

The records below are proposed tasks. Each needs its own reviewed implementation
claim. Priorities describe the sequence for this use case. Sizes are relative
estimates for a bounded implementation by someone familiar with the pipeline.

| Phase | Tasks | What must work before moving on |
| --- | --- | --- |
| A. Offline decision | [Dependency snapshot](../tasks/CF-vuln-snapshot-v1-dependency-evidence.md) (P0, M), [exception policy](../tasks/CF-vuln-exception-v1-policy-decisions.md) (P0, M), [isolated replay](../tasks/CF-foundry-replay-v1-isolated-ci.md) (P0, M) | Two clean replays agree on normalized content and decision. Independent fixtures cover new, known, regressed, expired, missing and ambiguous evidence. The isolated check has a verified toolchain and dependency set. |
| B. PR shadow check | [Review receipt](../tasks/CF-foundry-evidence-v1-review-receipts.md) (P0, M), [GitOps shadow gate](../tasks/CF-gitops-security-gate-v1-shadow-check.md) (P0, M) | Name a consenting consumer, acceptance owner and current manual baseline before integration. A second operator reproduces clean and adverse cases on the actual check path, then repeats the check for one reviewed rule change with refreshed evidence. |
| C. GitOps observation | [Read-only reconciliation](../tasks/CF-gitops-reconcile-v1-observation-diff.md) (P1, M), [verification and reporting](../tasks/CF-vuln-closure-v1-verification-and-reporting.md) (P1, M) | Follow reviewed source through a verified artifact binding, matching desired and observed digests, and independent closure evidence. Stale observations make current status unknown. A verified recurrence reopens the affected scope. |
| D. Extension after consumer evidence | [Linked projection check](../tasks/CF-foundry-projection-v1-linked-input-check.md) (P1, S), [SBOM and VEX correlation](../tasks/CF-vuln-component-v1-sbom-vex-correlation.md) (P2, M) | Pursue linked projections when a maintained consumer owns the source and generated model. Pursue component and VEX correlation when an actual review decision needs artifact-level inventory or supplier assertions. |

Receipts and isolated replay can begin independently of the vulnerability
schema. Keep their contracts generic until a real consumer shows which fields
are required. Begin projected vulnerability reports with a checked deterministic
adapter and the current renderer. The linked projection task generalizes that
check only after the report path demonstrates the need.

### Pilot and controls

Use a fictional service with one declared package dependency, two committed
lockfiles, an independently authored suite, and a fixed clock. Give the
maintainer one review to make. A fix removes the affected version from the new
lockfile. A second change leaves an affected version and relies on a claimed
exception. Replay the following checks and record the exact stage that failed.

| Control | Expected observation |
| --- | --- |
| Reorder equivalent scanner records | Same normalized content and verdict; retain the distinct raw evidence digest. |
| Add a high-severity finding for another package | Policy blocks the candidate. The old exception has a different scope. |
| Move the clock to the expiry instant | The formerly eligible exception becomes inactive. |
| Use a partial scan or an empty export with failed collection | Evidence is indeterminate. A successful, in-scope zero-finding scan remains distinguishable. |
| Resolve the dependency to a still-affected version | The finding remains visible and cannot be counted as verified fixed. |
| Hand-edit generated output | The artefact gate flags drift. |
| Change the generated summary contract and regenerate | Byte drift can pass. Frozen Go and TypeScript cases flag the changed contract. |
| Change the policy evaluator so it skips a severity boundary | Generated files can still match. Independent decision fixtures flag the wrong verdict. |
| Replay a passing receipt for another candidate, merge base or policy | The verifier refuses it before considering the verdict. |
| Submit a candidate that changes the workflow, scan scope, generator pin or exception | Protected inputs govern that evaluation. The proposed changes receive separate review. |
| Observe the old digest after merge, then the new digest with missing verification | Deployment differs in the first case. The second case is pending verification. |
| Observe the expected digest with an unrelated receipt or older out-of-order observation | The receipt cannot establish closure. The older observation cannot replace the accepted newer state. |
| Observe the new digest with a verified test, then revert to an affected digest | Closure applies to the verified scope. The later observation records recurrence. |

Pilot across at least five representative PR evaluations and two operators.
Measure current manual review effort and agree on runtime, overhead and
acceptable indeterminate rates before starting the cohort. Record manual and
shadow verdicts, disagreements, indeterminate resolution time, check duration,
operator assistance and restricted field disclosures. Before asking the owner
about enforcement, require each adverse control to behave as specified, resolve
severity and exception disagreements, and require zero restricted fields in
shared output. Keep the advisory check if coverage, producer trust, evidence
handling or recovery for incorrect blocks is unresolved. The consumer owner
records who can restore advisory mode and how to verify recovery.

The owner determines the accepted baseline, severity band, freshness window,
exception approvers, retention, and the environment or digest that can support
verified closure. Begin with the advisory pilot. Evaluate signing, required
checks and live pull reconciliation in separate adoption decisions.
