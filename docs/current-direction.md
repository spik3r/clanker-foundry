# Current direction and consumer gates

The [vulnerability management and GitOps roadmap](security-gitops-pipeline-plan.md)
proposes a separate consumer pilot and implementation backlog.

## Next work, 1 December 2026

Reviewed against main `21419d57323f04f64b95fb9b9ef587032cf8b1a9`.
The [README](../README.md) now identifies the public consumer examples and
optional integrations. The [Quickstart](../quickstart.md) includes the
lifecycle review and the general documentation example. These are entry points:
a bundled replay or an export that builds does not show that another operator
can make and review a real change.

| Order | Bounded next task | Acceptance and stop rule |
| --- | --- | --- |
| 1 | Reproduce the public homepage Blog-link check from a clean, pinned checkout using the existing consumer runner. Record the exact consumer and Foundry revisions, toolchain, model, separately reviewed BDD fixture and tested build outside the native packet. | An operator who did not write the adapter can run the documented path. The correct build passes; a local-only hidden-link or wrong-destination change fails the pertinent scenario even when output drift checks pass. A missing browser leaves that case not run. Record the command, elapsed setup time and any manual intervention. If a required pin or prerequisite cannot be established, record the gap instead of choosing a different fixture. |
| 2 | After step 1, rehearse one owner-approved, unmet homepage requirement that fits the existing model. Keep the model as the one source for generated content and freeze the expected behaviour separately before editing it. | Run both builds using the native homepage checks. In the offline review confirm the reported candidate commit label, model and suite digests against independently recorded inputs, and confirm the rendered report identifies the divergent case. The existing homepage packet has no build manifest; do not treat native model binding as proof of stale-build refusal. Mark unsupported checks not run. Use the [Mement0rq receipt identity check](consumer-pipeline-gates.md#reject-a-passing-receipt-from-the-wrong-build) only as a reference pattern for a separately scoped homepage adapter review if exact build binding is needed. If the need does not fit or the owner has not picked one, stop at the baseline; do not add a profile or runner to make the trial pass. |
| Parallel, optional | Compare the [Field Notes HTML](../skills/documentation-pipeline/README.md) with a scratch version using pinned Tesserae tokens or scoped prose CSS. | Compare the same fictional pages for offline rendering, local links, visible focus, narrow code/tables and print. Keep captions, structure and navigation intact; distinguish checks in a browser from structural tests. Keep Markdown, Word and PDF conversion unchanged. Do not adopt the stylesheet or change either repository's rendering contract without separate review. |

For steps 1 and 2, compare observed setup and review effort with the ordinary
consumer workflow before extending the approach. Keep pass, diverged, stale and
not-run outcomes distinct. Preserve the current implementation and activation
holds. This road map reserves no downstream task and does not authorise a site
release, a toolchain migration or a change of task ownership. Canonical records
govern any work claimed after this plan merges.

## Consumer update, 28 November 2026

The [personal homepage and blog case study](https://blog.kaitait.com/dev/thoughts/2026/11/28/i-only-wanted-to-add-a-link.html)
adds a real consumer to the dated plan below. The homepage model owns selected
content, not the full UI. An independent browser check caught a hidden Blog link
even though generation still matched. The [consumer gate guide](consumer-pipeline-gates.md)
separates that kind of check from model validation and generated-output drift.
The [offline review renderer](../modeling/lifecycle/revisionreview/README.md)
shows expected and observed behaviour together. These examples show that the
checks can catch different failures; they do not measure adoption costs or
establish general correctness.

**Next: make an outside contributor's review repeatable.** Start with the public
homepage's Blog link. Extend the consumer's existing browser check to bind its
review packet to the actual source and generated output. Do not add a generator
profile or a second test runner.

1. Freeze the expected destination, visibility with the menu closed and keyboard
   navigation independently of the homepage model. Record the exact consumer revision and the model,
   scenario fixture and built output identities used at execution.
2. Run the browser against the built site. In a disposable checkout, break only
   the rendered link. Expect the model, generated-output and build checks to
   stay green while the relevant browser case diverges. An unavailable browser
   must leave cases not run, never matching.
3. Give a second operator the pinned revision and documented commands. They
   should reproduce both the passing and failing reports without the author's
   help. Record setup time, missing steps and any intervention before deciding
   whether the adapter belongs in another consumer.

This is a proposed consumer follow-up, not a claim that the adapter has shipped,
that rollout is authorised, or that deployment is part of acceptance.


Reviewed against main `51e84dd` on 5 November 2026. This is the current priority
plan, not a replacement for dated evidence or canonical task claims. Task records
hold actual ownership and completion. Proposed work below needs its own reviewed
claim; none starts until this plan is merged.

## Owner update, 12 November 2026

The owner chose the route asked about in question 2 below: generated code from
reviewed models is the pipeline's only implementation route. The owner named a
first consumer repository; the feature is still open. Work on a shared generator
contract may start before it is chosen. The
[generator pipeline plan](generator-pipeline-plan.md) records these decisions
and the resulting order of work. The milestones and stop rules below still
apply to the consumer trial. The rest of this document is unchanged and dated.

## Owner update, 14 November 2026

The owner approved immediate Ctrl+C quitting in a standalone browser's open
filter input. This is implemented on main as `tuic` 1.5.2 in
[PR #164](https://github.com/spik3r/clanker-foundry/pull/164). Hosted browsers
still leave quitting to the host, and help remains captive.

The owner delegated the bounded consumer choice. The existing saved MCP
inventory screen in Monstera was selected as the native `6: MCP` page. This
records authorization and selection; consumer implementation and integration
belong in the consumer's own source and acceptance records. It establishes no
consumer acceptance or measured value. The existing human, repeatability,
value and runtime activation gates remain unchanged.

## Facts and remaining hypotheses

- The [skill pack](../README.md) is the primary usable asset. Its instructions and
  workflows do not require either optional modeling or orchestration tools.
- The [modeling path](model-driven-current-workflow.md) validates, generates and
  compares a bounded lifecycle/v1 design over fixed task/command data. It does not
  generate a complete app or establish that a valid model is the right design.
- The latest [admitted builder trial](../examples/model-builder-go/admitted-run/evidence.md)
  joined preparation, a fresh agent-written private Go candidate, source review,
  admission and separately authorized execution. Both binaries passed thirty
  literals and three isolation tests. This is one fictional pure-function trial,
  not a maintained consumer feature, human acceptance or general agent reliability.
  Its real Q_use and visual gates remain open; earlier C06 evidence is unchanged.
- The [runtime](../runtime/README.md) is optional and separate from the modeling
  demo. The [rollout guide](deterministic-orchestration-rollout.md) keeps the sample
  namespace inactive; implementation and CI evidence do not activate it or migrate
  existing claims.

The [pipeline goal](model-driven-pipeline.md) is working software with a versioned
account of intent and checks. Lower cost, fewer defects, faster delivery and
clearer review remain hypotheses. Neither matching hashes nor more reports measure
those benefits. The engineering foundations are useful; real consumer value and
independent usability remain unproven.

## Working assumption and owner decisions

The near-term emphasis is a working assumption: investigate a usable model-to-code
outcome while preserving the skill pack as the primary product. No actual consumer,
user, feature, implementation route or acceptance threshold has yet been selected
for this plan. If that emphasis is wrong, the owner should revise it before a
consumer implementation is chosen.

Before the first consumer milestone, answer these questions in the actual brief:

1. Who has the real job, what outcome do they need, and which existing repository
   and bounded feature will exercise it? Who accepts the model's meaning and result?
2. Which route fits: generated supported code, agent-written code from a reviewed
   model, or ordinary engineering? What remains outside the profile, including
   input validation, persistence, authentication, UI or concurrency?
3. What real successful and refused examples must hold, which policy choices are
   unresolved, and who will independently state/check the expected results?
4. What is the current effort and failure/review baseline? What observable benefit
   and maximum modeling/review overhead will the owner accept, over which changes?
5. Who can try the workflow without its author supplying missing steps, and what
   evidence will let the owner accept, revise or stop it?

Do not copy fictional decisions into these answers or manufacture baseline
numbers. A blocking policy question stays open. Tool passes do not resolve human
acceptance, real-use authorization or the example's Q_use.

## Milestones in dependency order

| Milestone | Acceptance evidence | Stop or re-scope when |
| --- | --- | --- |
| 1. Real consumer contract and fit | Named user/job, maintained target and decision owner; explicit route/profile fit and non-goals; independently frozen expected examples; observed baseline and owner-agreed benefit/overhead criteria. | No owner can judge success, a core need cannot be expressed without omission, or a blocking decision remains unanswered. Use ordinary engineering where appropriate; do not expand the language speculatively. |
| 2. Maintained feature and requirement change | One real consumer action reaches integrated behavior using the selected route; surrounding engineering is explicit; independent acceptance and existing regressions run. One meaningful requirement revision identifies stale evidence before reuse, then updates the maintained feature and rechecks it under renewed review. The owner assesses the result. | The result is still only a private fixture/report, integration changes the intended semantics, or model/code/expectation disagreements are hidden rather than investigated. |
| 3. Independent repeatability and value | A non-author operator completes a second agreed change from clean setup. Record actual effort, errors, review findings and support interventions against the baseline. Simplify or consolidate observed friction without weakening review or execution boundaries. | Overhead exceeds the agreed limit without the agreed benefit, author intervention remains necessary, or evidence cannot distinguish an improvement from one successful demonstration. Stop or change the approach instead of adding another wrapper. |

These gates do not promise a measured improvement or choose the missing criteria.
A green fictional replay is not milestone 1 or 2. A meaningful profile extension
needs a specific consumer requirement, separate scope and independent checks.

## Bounded supporting work after this plan merges

The primary product step remains the owner answering the consumer questions.
Two supporting outcomes can improve the current baseline without pretending to
satisfy those questions. These are dependencies and boundaries, not a second live
backlog; consult canonical task records for any later claim or result.

- **Current runtime status:** reconcile the implementation/status overlay and
  rollout account with actual source and CI. Preserve dated plans and evidence;
  distinguish implemented behavior, observed checks and actual activation. Do not
  activate dispatch, migrate claims, reopen held recovery work or expand runtime.
- **Cold operator observation:** an independent operator follows the current public
  modeling path from its declared setup, recording actual commands, missing steps,
  friction, unresolved choices and unavailable checks. Fix only observed guide or
  navigation defects under bounded review. Do not add a wrapper by default or
  relabel an expert-guided fictional replay as a real consumer or value result.

Recommend runtime maintenance only until a demonstrated consumer need establishes
a dependency: correctness/regression fixes and accurate operating
information remain useful. This prioritization changes no authority or rollout
policy. Keep runtime activation and any future integration separately reviewed.
Pause speculative CLI/report proliferation, language/standards expansion and
runtime features. Revisit those choices from consumer evidence, not accumulated
fixture passes. Review and merge each bounded change before assigning more work.
