# Clanker Foundry quickstart

**Start with one small change in an existing project.** Foundry also works
from a blank repo, but start by proving one rule or workflow step, not by asking
it to generate a whole app. You don't need to install agent skills or use an
AI assistant to run the examples below.

## What it does

Foundry turns a reviewed model into reproducible files for the model types it
supports. For example, it can generate the same JSON validation rule in Go and
TypeScript, produce Go code for a finite state workflow, or render a process
diagram. It also has reusable documentation templates and agent skills; those
are optional and separate from the generator.

The loop is **requirement → model review → generate → check for drift →
run independent acceptance tests → review the evidence**. The model defines
the rule; the acceptance scenarios define what a user should see. Keep the
scenarios separate so they can catch a wrong rule as well as wrong code.

## Choose what to generate

- A JSON rule in Go and TypeScript: [generate a predicate](#2-generate-code-in-a-throwaway-project).
- A finite workflow in Go: [use the lifecycle generator](modeling/lifecycle/README.md).
- A read-only record browser for a Go terminal app: [use the TUI generator](modeling/tui/README.md).
- Word, Markdown and PDF from reviewed report facts: [use the security report model](modeling/diagram/SECURITY-REPORT.md).
- Operational documentation in Markdown, blog HTML, Word and PDF: [try the Field Notes example](skills/documentation-pipeline/README.md#try-the-example).

See the [modeling index](modeling/README.md) for supported outputs and limits.
[Review HTML](#1-try-a-review-before-changing-your-project) presents the model
and acceptance evidence; it does not generate an application.

## Turn rough notes into a draft

With the [brain-dump distiller](skills/braindump-distiller/README.md) available
in your agent, paste your sanitised notes into a private chat and ask for a
“short professional summary,” a “one-page internal security brief,” or a
“private bug bounty report draft.” These organise existing observations and
evidence without running new tests or submitting a report. See the [worked example](skills/braindump-distiller/assets/notes-to-draft-example.md)
for the same notes in both formats. This is an optional agent writing skill,
not deterministic code generation.

To use these modes in your own agent, [install or update the skill](README.md#install-agent-skills)
from Foundry's current `main` branch. The detached checkout below is for
reproducing the generator tutorial; it has the older, plan-only skill.

For structured intake, a one-page internal triage brief, or a fix verification
note, see the [security reporting kit](templates/security-reporting/README.md).
For a full vulnerability report or dependency remediation update, use the
[Word, Markdown and PDF templates](skills/security-report-writer/README.md).
To generate Word, Markdown and PDF together from reviewed facts, use the
[security report model](modeling/diagram/SECURITY-REPORT.md).

## 1. Try a review before changing your project

Use Git, Bash, Python 3 and [Go **1.27.3**](https://go.dev/dl/#go1.27.3) on
your PATH. The walkthrough checks the exact Go version before downloading or
building anything. Run this in Bash in a
directory where you can create a checkout. It uses a known Foundry commit and
runs the bundled example locally; it does not install anything globally.

```bash
FOUNDRY="$(pwd -P)/clanker-foundry"
(
  set -euo pipefail
  export GOTOOLCHAIN=local GOWORK=off
  if ! go_version="$(go env GOVERSION 2>/dev/null)"; then
    printf 'Cannot find a working Go compiler on PATH. Use Go 1.27.3.\n' >&2
    exit 1
  fi
  if [[ "$go_version" != go1.27.3 ]]; then
    printf 'Expected Go 1.27.3, found %s. Put Go 1.27.3 first on PATH.\n' "$go_version" >&2
    exit 1
  fi
  git clone https://github.com/spik3r/clanker-foundry.git "$FOUNDRY"
  git -C "$FOUNDRY" checkout --detach d5f848b736fd616b016de79e057252bf92a2c348
  cd "$FOUNDRY/modeling/lifecycle"
  review_dir="$(mktemp -d)"
  export GOCACHE="$review_dir/go-cache"
  go run ./cmd/foundryreview --tutorial > "$review_dir/unrun.html"
  ./revisionreview/acceptance-html.sh > "$review_dir/replay.html"
  printf 'Open unrun.html and replay.html in %s\n' "$review_dir"
)
```

Open the files in your browser. **Not run** means there are expectations but
no observation. In the replay, compare the before/after model with what each
revision returned. **Matching** means an observed result met that scenario's
expectation, including an expected refusal. It does not mean a human has
approved the design.

## 2. Generate code in a throwaway project

If you jumped here from the chooser, first run
the [pinned checkout block in step 1](#1-try-a-review-before-changing-your-project). Keep the same Bash
session so `FOUNDRY` still points to that checkout. Then run this block to make
a scratch project.

The example rule accepts an article only when `editoriallyReviewed` is
literally `true`. Go and TypeScript are generated from the same JSON model.

```bash
(
  set -euo pipefail
  umask 077
  export GOTOOLCHAIN=local GOWORK=off GOPROXY=off
  demo="$(mktemp -d)"
  export GOCACHE="$demo/go-cache"
  mkdir "$demo/project"
  cd "$demo/project"
  git init -q

  cat > rule.json <<'JSON'
{
  "profile": "json-boolean/v1",
  "root": {
    "type": "object",
    "additionalProperties": false,
    "properties": [
      {"name": "editoriallyReviewed", "required": true,
       "schema": {"type": "boolean", "const": true}}
    ]
  }
}
JSON

  cat > foundry.json <<JSON
{
  "projectVersion": "foundry-project/v1",
  "foundry": {"revision": "$(git -C "$FOUNDRY" rev-parse HEAD)"},
  "outputs": [{"generator": "jsonvalidator", "model": "rule.json", "out": "generated"}]
}
JSON

  go -C "$FOUNDRY/modeling/foundrygen" build -o "$demo/foundrygen" ./cmd/foundrygen
  "$demo/foundrygen" plan     --project . --foundry "$FOUNDRY"
  "$demo/foundrygen" generate --project . --foundry "$FOUNDRY"
  "$demo/foundrygen" check    --project . --foundry "$FOUNDRY"
  printf 'Inspect rule.json and generated/ in %s\n' "$PWD"
)
```

Look for `create` in the plan, then `generated` and `ok`. The output
contains `validator.go`, `validator.ts` and `foundry-manifest.json`.
`plan` and `check` don't write project outputs; `generate` does. This
exercise proves generation and drift checking, not application acceptance.

**Optional:** [run independent Go and TypeScript behaviour checks](examples/quickstart-behaviour/README.md)
on a scratch copy. A wrong model can generate cleanly and still fail these
checks.

For a report instead of a validator, [try the security report starter](modeling/diagram/SECURITY-REPORT.md#use-the-project-pipeline). It creates a separate project with fictional progress and finding models, then generates Word, Markdown and PDF. Use a separate clean Foundry checkout containing the linked guide and examples with Go 1.27.4 on your PATH, rather than reusing the validator checkout and Go 1.27.3 above.

**Optional:** [run the parcel rehearsal](https://github.com/spik3r/clanker-foundry/blob/d5f848b736fd616b016de79e057252bf92a2c348/modeling/lifecycle/mergerehearsal/README.md)
from the same pinned checkout. It runs compiled Go generated from an invented
parcel workflow and checks that deliberately broken rules fail against unchanged
expectations. It does not test the Go or TypeScript validators generated above.

## 3. Use it on your own repo

1. **Pick a small, testable change.** Use a branch and write down the behaviour
   you want, what should stay unchanged, and one case that must fail. For the
   article example: a reviewed article appears, an unreviewed one doesn't,
   and unrelated pages keep working.
2. **Review the model and pin the generator.** For a supported rule, add the
   model and a `foundry.json` like the example. Use a dedicated output
   directory, not a directory with hand-written files. If the model type
   doesn't fit, keep the change in ordinary code rather than inventing a new
   generator for the first trial.
3. **Plan, generate and check.** Review the diff. Make your app call the
   generated code at the real decision point; generating a file doesn't wire
   it into an app. Re-run `check` in CI to catch drift.
4. **Run separate acceptance tests.** Write literal expected results from the
   requirement, not by copying the model or its output. Test through the real
   entry point: the route, CLI or API a user calls. In a disposable copy,
   deliberately break the integration and confirm the acceptance test fails
   even when generated files still match. Keep that mutation out of the PR.
5. **Review before merging.** Share the model diff, generated diff, and
   expected versus observed behaviour for the exact revision. Record tests
   you didn't run. The repo's normal approval, CI and deployment rules still
   apply.

### What to expect at review

| Check | What it tells you |
| --- | --- |
| Model review | Whether the proposed rule matches what people want. |
| Generation check | Whether the declared generated files match the pinned model and generator. |
| Acceptance run | Whether the tested code agrees with the separately written expectations. |
| HTML review | A readable comparison. Foundry can run its native lifecycle example; for an external app, the app's test runner supplies the outcomes. The HTML does not independently verify those reported outcomes. |

A good first result is one small, reviewable PR, with reproducible generation
and an acceptance check that fails for the right reason. Foundry won't
automatically build the rest of the app, install CI gates, approve a PR, or
deploy it.

[Generator reference](https://github.com/spik3r/clanker-foundry/blob/d5f848b736fd616b016de79e057252bf92a2c348/modeling/foundrygen/README.md) ·
[Lifecycle walkthrough](https://github.com/spik3r/clanker-foundry/blob/d5f848b736fd616b016de79e057252bf92a2c348/modeling/lifecycle/revisionreview/README.md) ·
[Consumer verification guide](https://github.com/spik3r/clanker-foundry/blob/d5f848b736fd616b016de79e057252bf92a2c348/docs/consumer-pipeline-gates.md)
