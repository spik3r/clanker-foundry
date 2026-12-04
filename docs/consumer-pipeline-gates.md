# Verify a consumer that uses Foundry

Use three separate gates. They answer different questions and should not share
a single pass label.

| Gate | Run | Evidence |
| --- | --- | --- |
| Model | Validate the reviewed source and project it to named inputs. Run the projector's check mode. | Invalid models are refused and committed projections match the source. |
| Artefacts | Pin a clean Foundry revision in `foundry.json`. Run [`foundrygen plan`, `generate` and `check`](../modeling/foundrygen/README.md). | Each declared output has a matching generator identity and verified manifest. Stale or edited generated files fail the check. |
| Behaviour | Build the consumer and run an independent acceptance runner against its actual public entry point. | Expected and observed results agree. A deliberate fault outside the model is detected. |

Projecting cases from a model can cover all declared routes or states without
duplicating them by hand. It can also duplicate a mistake in the model. Keep
a small set of requirements, expected refusals or public interfaces as
separately reviewed literals. The runner must observe the built application
rather than invoke the same routine that produced the expectation.

When recording a result, name the source and generator revisions, the commands
that ran, the independent cases, what the deliberate fault changed, and
anything that was not exercised. A successful artefact check alone is not
acceptance. None of these steps approves a deploy.

## Worked pilot: Mement0rq article routes

The [public site repository](https://github.com/spik3r/mement0rq-website) has
one site model for route paths, metadata and article status. The pilot extends
its existing architecture and article sequence projections with a generated
browser case inventory, and uses a clean, pinned Foundry checkout for both
diagram bundles. The existing React components are hand-written. This is a
model-driven consumer and an artefact verification example, not a general
application generator.

The browser acceptance runner reads the inventory but not React modules. It
observes the built local SPA: the article index, route links, direct deep links,
headings, metadata, dates, return links and the unlinked draft. Independently
fixed route paths and body headings keep a model mistake from silently
redefining those public expectations.

For the negative control, append an incorrect suffix to the React index
links without editing the model or the case inventory. Building and checking
the model should still pass; browser acceptance should fail on the rendered
hrefs. Apply the fault in an isolated checkout, then remove it and rerun.
A direct HTTP request is insufficient here: an SPA fallback can return the
same shell for both a good route and a nonexistent article.

The pilot covers the site's built client, not Cloudflare's Worker, production
routing, search engine rendering or the whole pipeline for generated code.
For the latter, start with the [bounded lifecycle workflow](model-driven-current-workflow.md)
and its separately authored literal suites.

## Reproduce a dual-language consumer decision

Use this when one maintained consumer uses a generated
[`json-boolean/v1` predicate](../modeling/jsonvalidator/README.md) in both Go
and TypeScript. Keep the policy model, literal fixture and real call sites
separate. For example, an editorial rule may require a publishable status and
an article-page fact; the consumer, not the generator, determines that fact
from its actual records. Test that adapter against those records, not only
against hand-built inputs to the predicate.

1. Start with clean, disposable copies of the consumer and the Foundry commit
   pinned by its `foundry.json`. Record their full Git revisions and the
   generator, runtime and application compiler versions. Build `foundrygen`
   from the pinned checkout using that revision's toolchain. Keep that
   toolchain on `PATH` when `foundrygen` invokes the generators. A consumer
   can need a different Go version; don't silently substitute one for the other.
2. From the consumer, run the artefact gate. The commands below assume
   `FOUNDRY` is the absolute path to the pinned checkout and
   `FOUNDRYGEN` is the absolute path to the built executable:

   ```sh
   "$FOUNDRYGEN" plan --project . --foundry "$FOUNDRY"
   "$FOUNDRYGEN" check --project . --foundry "$FOUNDRY"
   ```

   Keep the raw policy SHA-256, its canonical digest from
   `foundry-manifest.json`, and the file digests for `validator.go` and
   `validator.ts` distinct. For determinism, run `generate` only in a
   disposable copy and compare the resulting bytes with the checked-in
   artefacts. A successful `check` already compares against regeneration
   and leaves the tracked outputs untouched.
3. Run both consumer-side suites against the same independently frozen
   literal cases, then run the real adapter against actual consumer records.
   A Node 24 test importing the generated TypeScript proves execution of
   those literals; it does not replace typecheck, the normal consumer build
   or browser behaviour. If the consumer exposes the decision through a UI,
   run its existing browser acceptance separately and report it as not run
   if it was unavailable. Record exact commands, exits, and the observed
   decisions, not just a test count.
4. Prove that the gates distinguish failure modes. In a separate copy, append
   one newline to the generated TypeScript without touching the model or
   cases. The pinned check should exit 3 and identify the modified artefact
   even though its decisions may be identical. Keep a fresh model but use the
   wrong clean Foundry revision for a separate pin control: expect refusal
   before generation. Neither negative modifies the original checkout.
   When changing policy itself, also try regenerating an intentionally wrong
   constant: drift can still pass while the unchanged literals fail.
5. Use [the existing offline renderer](../modeling/lifecycle/revisionreview/README.md#offline-acceptance-review)
   to present results from a `foundry-review-evidence/v1` packet. Bind observations
   to the tested candidate revision and literal-suite digest. Record actual
   outputs or reference the raw receipts rather than copying expectations into
   observations. If there was no policy change, say so rather than inventing a
   distinct baseline. A rendered receipt is a review aid, not an authenticated
   attestation, release sign-off or proof of deployment.

These checks make a single maintained rule repeatable. They do not suggest that
an application, its editorial UI, or live deployment was generated.

### Reject a passing receipt from the wrong build

A browser suite can pass on both old and new builds when public behaviour
was intentionally preserved. Before reviewing a reused observation, compare
its build identity independently of its behaviour. The read-only verifier
below accepts standard SHA-256 lists and never builds, fetches, or modifies
the consumer:

```sh
node /path/to/foundry/scripts/verify-consumer-receipt.mjs expected.sha256 evidence/
```

The observed root must be a directory, and every required receipt file must
be a regular file, not a symbolic link. Verify only a stable copy with no
concurrent writers.

Use an independently prepared `expected.sha256`, never one copied from the
receipt under review. Assemble the following facts in this order on each side:

- `revision.txt`: the exact accepted consumer and generator revision records.
  The browser JavaScript harness is part of the clean pinned consumer
  revision. Run that harness from the pinned source, not an edited copy.
- `model.json`: the exact reviewed policy bytes.
- `foundry-manifest.json`: the verified manifest for the generated Go and
  TypeScript files.
- `suite.json`: the exact browser acceptance inventory actually used. This is
  distinct from the frozen Go and TypeScript predicate literals; keep those
  literal inputs and their results separately.
- `build.sha256`: the deterministic relative-path checksum inventory of the
  built consumer. Generate the expected inventory from a separate build of
  the accepted revision or use a previously independently frozen inventory.
  Do not hash the observed directory to establish the expected answer.

Use the inventory helper on independently built and served directories:

```sh
node /path/to/foundry/scripts/build-inventory.mjs expected-build/ > expected/build.sha256
node /path/to/foundry/scripts/build-inventory.mjs served-build/ > evidence/build.sha256
cmp expected/build.sha256 evidence/build.sha256
# Run the pinned browser suite now and record its verdict separately.
node /path/to/foundry/scripts/build-inventory.mjs served-build/ > evidence/build.after.sha256
cmp evidence/build.sha256 evidence/build.after.sha256
```

Stop if any command fails; do not stage a failed or empty inventory. Keep all
inventory files outside the directories being scanned. Each regular file,
including dotfiles, contributes its SHA-256 and slash-separated relative path;
rows are sorted by path bytes. Components must use ASCII letters, digits,
periods, underscores or hyphens. The helper refuses unsupported names, symlinks,
special files and empty builds instead of skipping them. Full comparison catches
additions that checking only the original list would miss. The endpoint
snapshots are not per-response evidence; use a private snapshot with no other
writers.

Generate the observed inventory from the exact served snapshot, before
running the browser. Keep the snapshot private with no concurrent writers and
verify its checksum inventory again afterward. Record the browser's actual
exit separately; neither a missing browser nor a nonzero exit counts as a
behaviour pass. Copy the unchanged log to `acceptance.log` and append that
file's checksum to the observed list. For example, from the expected staging
directory and the observed evidence directory respectively:

```sh
sha256sum revision.txt model.json foundry-manifest.json suite.json build.sha256 > expected.sha256
sha256sum revision.txt model.json foundry-manifest.json suite.json build.sha256 acceptance.log > receipt.sha256
```

First run the verifier on a fresh matching observation. As a control, replace
only the observed inventory with one from a known older build whose browser
suite still passes, and recreate that old observation's checksum list.
Verification must refuse it even though behaviour looked unchanged. The
verifier checks the supplied identity and file bytes, not who captured them,
whether the inventory was honestly collected, whether the log says tests
passed, or whether a build came from a particular source tree. Preserve the
independent manifest and command receipts; this is not signed provenance.
