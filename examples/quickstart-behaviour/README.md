# Execute the generated Quickstart validator

This optional check extends the [Quickstart scratch project](../../quickstart.md#2-generate-code-in-a-throwaway-project)
without changing it. In a separate scratch copy, change the single model to
require both editorial review and policy acknowledgement. The Go assertions
below are literals authored from that requirement, not taken from generator
output. Inspect them before running the example.

Use the same pinned `FOUNDRY` checkout and Go toolchain as the Quickstart, plus
Python 3. Set `PROJECT` to the absolute project path printed in step 2. This
runs only local fictional data and needs no credentials.

```bash
(
  set -euo pipefail
  : "${FOUNDRY:?Set FOUNDRY to the same pinned Quickstart checkout}"
  : "${PROJECT:?Set PROJECT to the path printed in Quickstart step 2}"
  cli="$(dirname "$PROJECT")/foundrygen"
  work="$(mktemp -d)"
  export GOTOOLCHAIN=local GOWORK=off GOPROXY=off GOSUMDB=off
  export GOCACHE="$work/go-cache"
  cp "$PROJECT/rule.json" "$PROJECT/foundry.json" "$work/"
  cd "$work"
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

  # The old artifact compiles but fails the acceptance for the changed rule.
  "$cli" generate --project . --foundry "$FOUNDRY"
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
  "$cli" plan --project . --foundry "$FOUNDRY"
  "$cli" generate --project . --foundry "$FOUNDRY"
  "$cli" check --project . --foundry "$FOUNDRY"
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
  if go test -count=1 . > wrong-rule.log; then exit 1; fi
  grep -F -- '--- FAIL: TestReviewedAndAcknowledged/ack_false' wrong-rule.log
  printf 'Scratch sources and logs: %s\n' "$work"
)
```

Expect a baseline assertion to fail, a `replace` plan and all five cases to
pass after regeneration. The intentionally wrong rule also passes drift
checking because its files match that model, but fails the unchanged assertions.
This runs the Go output only; it does not verify TypeScript behaviour, approval,
human acceptance or other integration requirements. The final scratch model
is deliberately wrong. Do not copy it or its outputs back into the project.
