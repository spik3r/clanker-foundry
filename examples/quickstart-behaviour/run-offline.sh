#!/usr/bin/env bash
set -euo pipefail

usage() {
  printf 'Usage: %s --foundry CLEAN_PINNED_CHECKOUT --project QUICKSTART_SCRATCH_PROJECT\n' "${0##*/}" >&2
  exit 2
}

not_run() {
  printf 'NOT RUN: %s\n' "$1" >&2
  exit 2
}

[[ $# == 4 && $1 == --foundry && $3 == --project ]] || usage
for tool in git python3 go node; do
  command -v "$tool" >/dev/null || not_run "Missing $tool on PATH."
done
export GOTOOLCHAIN=local GOWORK=off GOPROXY=off GOSUMDB=off GOFLAGS= GOENV=off
export GIT_OPTIONAL_LOCKS=0 GIT_NO_REPLACE_OBJECTS=1 GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
unset NODE_OPTIONS GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_INDEX_FILE
unset GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_CONFIG_COUNT GIT_CONFIG_PARAMETERS
go_version=$(go env GOVERSION 2>/dev/null) || not_run 'Cannot identify the Go toolchain.'
[[ "$go_version" == go1.27.3 ]] || not_run "Expected go1.27.3, found $go_version."
node_version=$(node --version 2>/dev/null) || not_run 'Cannot identify the Node runtime.'
case "$node_version" in v24.*) ;; *) not_run "Expected Node 24, found $node_version." ;; esac

readonly revision=d5f848b736fd616b016de79e057252bf92a2c348
source=$(cd -- "$2" && pwd -P) || not_run 'The staged Foundry checkout directory is unavailable.'
project=$(cd -- "$4" && pwd -P) || not_run 'The staged Quickstart project directory is unavailable.'
top=$(git -C "$source" rev-parse --show-toplevel 2>/dev/null) ||
  not_run 'Provide the root of the staged Foundry checkout.'
[[ "$top" == "$source" ]] || not_run 'Provide the root of the staged Foundry checkout.'
head=$(git -C "$source" rev-parse HEAD 2>/dev/null) || not_run 'Cannot read staged Foundry HEAD.'
[[ "$head" == "$revision" ]] || not_run "Expected Foundry $revision, found $head."
if git -C "$source" symbolic-ref -q HEAD >/dev/null; then
  not_run 'The staged Foundry checkout must be detached.'
fi
checkout_status=$(git -C "$source" -c core.fsmonitor=false status --porcelain --untracked-files=all --ignored=matching) ||
  not_run 'Cannot inspect the staged Foundry checkout.'
[[ -z "$checkout_status" ]] || not_run 'The staged Foundry checkout must be clean.'

objects=$(git -C "$source" rev-parse --path-format=absolute --git-path objects 2>/dev/null) ||
  not_run 'Cannot locate the staged Git object store.'
[[ "$objects" == /* && "$objects" != *$'\n'* && "$objects" != *$'\r'* && -d "$objects" ]] ||
  not_run 'The staged Git object store path is unavailable.'

umask 077
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
work="$scratch/project"
mkdir "$work"
cd "$work"
export GOCACHE="$scratch/go-cache"
# Copy and validate the inputs actually consumed, without running project code.
python3 - "$project" <<'PY_INPUT' || not_run 'Use the unchanged project from Quickstart step 2.'
import hashlib
from pathlib import Path
import sys

source = Path(sys.argv[1])
expected = {
    "rule.json": "54582615a1ad018616e1763b529e3751683db4efb03dccdcb1ad8c6de935f260",
    "foundry.json": "105f32973fbb7f9753f2f808d009eb9bd27a7108ae623d1582dde9445224df1c",
}
for name, sha in expected.items():
    path = source / name
    if path.is_symlink() or not path.is_file():
        raise SystemExit(1)
    with path.open("rb") as stream:
        content = stream.read(4097)
    if len(content) > 4096 or hashlib.sha256(content).hexdigest() != sha:
        raise SystemExit(1)
    Path(name).write_bytes(content)
PY_INPUT

# Materialize the pinned commit from the local Git objects, never from the
# supplied worktree's bytes or checkout config. The alternate is read-only;
# any unavailable object fails with Git transports disabled.
FOUNDRY="$scratch/foundry"
git init --quiet --template='' --object-format=sha1 "$FOUNDRY" ||
  not_run 'Cannot initialize the isolated Foundry checkout.'
mkdir -p "$FOUNDRY/.git/objects/info"
printf '%s\n' "$objects" > "$FOUNDRY/.git/objects/info/alternates"
git -C "$FOUNDRY" -c core.hooksPath=/dev/null checkout --quiet --detach "$revision" ||
  not_run 'The pinned commit cannot be materialized from the local Git objects.'

printf 'Foundry %s; Go %s; Node %s\n' "$revision" "$go_version" "$node_version"
cli="$work/foundrygen"
go -C "$FOUNDRY/modeling/foundrygen" build -o "$cli" ./cmd/foundrygen
mkdir generated-typescript

require_plan() {
  "$cli" plan --project . --foundry "$FOUNDRY" > plan.json
  python3 - "$1" <<'PY_PLAN'
import json, sys
with open("plan.json", encoding="utf-8") as stream:
    plan = json.load(stream)
rows = plan["outputs"]
if plan["planVersion"] != "foundry-plan/v1" or len(rows) != 1 or rows[0]["action"] != sys.argv[1]:
    raise SystemExit("Unexpected Quickstart generation plan.")
print("plan: " + sys.argv[1])
PY_PLAN
}

  cat > go.mod <<'MOD'
module fictional.example/quickstart-consumer

go 1.27.3
MOD
  cat > policy_test.go <<'GO'
package consumer

import (
	"testing"

	validator "fictional.example/quickstart-consumer/generated"
)

func TestReviewedAndAcknowledged(t *testing.T) {
	for _, tc := range []struct {
		name string
		input map[string]any
		allow bool
	}{
		{"both_true", map[string]any{"editoriallyReviewed": true, "policyAcknowledged": true}, true},
		{"ack_missing", map[string]any{"editoriallyReviewed": true}, false},
		{"ack_false", map[string]any{"editoriallyReviewed": true, "policyAcknowledged": false}, false},
		{"review_false", map[string]any{"editoriallyReviewed": false, "policyAcknowledged": true}, false},
		{"extra_field", map[string]any{"editoriallyReviewed": true, "policyAcknowledged": true, "privateNote": "fictional"}, false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			if validator.Validate(tc.input) != tc.allow {
				t.Fatal("result differs from the reviewed literal")
			}
		})
	}
}
GO

# The old artifact passes drift checks but not the changed requirement.
require_plan "create"
"$cli" generate --project . --foundry "$FOUNDRY"
"$cli" check --project . --foundry "$FOUNDRY"
cp generated/validator.ts generated-typescript/old.ts
if go test -count=1 . > baseline.log; then exit 1; fi
grep -F -- '--- FAIL: TestReviewedAndAcknowledged/ack_missing' baseline.log

# Change only the model. The reviewed literal checks stay untouched.
python3 - <<'PY'
import json
from pathlib import Path
p = Path("rule.json")
model = json.loads(p.read_bytes())
model["root"]["properties"].append({
    "name": "policyAcknowledged", "required": True,
    "schema": {"type": "boolean", "const": True},
})
p.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
PY
require_plan "replace"
"$cli" generate --project . --foundry "$FOUNDRY"
"$cli" check --project . --foundry "$FOUNDRY"
cp generated/validator.ts generated-typescript/right.ts
go test -count=1 -v .

# Negative control: faithfully generate from the wrong rule in scratch.
python3 - <<'PY'
import json
from pathlib import Path
p = Path("rule.json")
model = json.loads(p.read_bytes())
model["root"]["properties"][-1]["schema"]["const"] = False
p.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
PY
"$cli" generate --project . --foundry "$FOUNDRY"
"$cli" check --project . --foundry "$FOUNDRY"
cp generated/validator.ts generated-typescript/wrong.ts
if go test -count=1 . > wrong-rule.log; then exit 1; fi
grep -F -- '--- FAIL: TestReviewedAndAcknowledged/ack_false' wrong-rule.log

node --input-type=module - "$work" <<'JS'
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const cases = [
  ['both_true', '{"editoriallyReviewed":true,"policyAcknowledged":true}', true],
  ['review_string', '{"editoriallyReviewed":"true","policyAcknowledged":true}', false],
  ['ack_string', '{"editoriallyReviewed":true,"policyAcknowledged":"true"}', false],
  ['array', '[true,true]', false],
  ['review_missing', '{"policyAcknowledged":true}', false],
  ['ack_missing', '{"editoriallyReviewed":true}', false],
  ['ack_false', '{"editoriallyReviewed":true,"policyAcknowledged":false}', false],
  ['null', 'null', false],
  ['extra', '{"editoriallyReviewed":true,"policyAcknowledged":true,"privateNote":"fictional"}', false],
];
for (const [phase, expectedFailures] of [
  ['old', ['both_true', 'ack_missing']],
  ['right', []],
  ['wrong', ['both_true', 'ack_false']],
]) {
  const path = resolve(process.argv[2], 'generated-typescript', phase + '.ts');
  const { validate } = await import(pathToFileURL(path));
  const failures = cases.filter(([, raw, expected]) => validate(JSON.parse(raw)) !== expected);
  assert.deepEqual(failures.map(([id]) => id), expectedFailures);
  console.log(phase + ': ' + (cases.length - failures.length) + '/' + cases.length);
}
JS
