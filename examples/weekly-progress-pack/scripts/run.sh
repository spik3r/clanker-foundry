#!/bin/sh
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
pack_dir=$(CDPATH= cd -- "$script_dir/.." && pwd)
foundry_revision=448a3c57f58b9a5aed51fec33207e011f033a725
tesserae_revision=98bbd7abacfa333448c3b3a38c5250707a93e594
: "${FOUNDRY:?Set FOUNDRY to a clean pinned Foundry checkout}"
: "${TESSERAE:?Set TESSERAE to a clean pinned Tesserae checkout}"
: "${NODE:?Set NODE to the pinned Node.js 24.24.0 binary}"
test "$("$NODE" --version)" = v24.24.0 || { echo "Node.js version mismatch" >&2; exit 2; }
test "$(git -C "$FOUNDRY" rev-parse HEAD)" = "$foundry_revision"
test -z "$(git -C "$FOUNDRY" status --porcelain)"
test "$(git -C "$TESSERAE" rev-parse HEAD)" = "$tesserae_revision"
test -z "$(git -C "$TESSERAE" status --porcelain)"

work=$(mktemp -d "${TMPDIR:-/tmp}/weekly-progress-pack.XXXXXX")
export GOPATH="$work/go-path"
export GOCACHE="$work/go-cache"
export GOTOOLCHAIN=go1.27.4
mkdir -p "$GOPATH" "$GOCACHE"
go_version=$(go version)
case "$go_version" in
  *"go1.27.4"*) ;;
  *) echo "Go version mismatch: $go_version" >&2; exit 2 ;;
esac
printf 'Foundry %s\nTesserae %s\n%s\nNode %s\n' \
  "$foundry_revision" "$tesserae_revision" "$go_version" "$("$NODE" --version)"
go -C "$FOUNDRY/modeling/diagram" build -o "$work/diagramgen" ./cmd/diagramgen
go -C "$FOUNDRY/modeling/foundrygen" build -o "$work/foundrygen" ./cmd/foundrygen

build_project() {
  project=$1
  mkdir -p "$project"
  cp "$pack_dir/project/foundry.json" "$project/foundry.json"
  python3 "$script_dir/project_models.py" --pack "$pack_dir" --project "$project"
  for period in week-2026-12-20 week-2026-12-27; do
    "$work/diagramgen" bind "$pack_dir/models/dashboard-template.json" \
      "$project/data/$period.json" > "$project/models/dashboard-$period.json"
  done
  for model in architecture.json process.json report-week-2026-12-20.json \
      report-week-2026-12-27.json dashboard-week-2026-12-20.json \
      dashboard-week-2026-12-27.json; do
    "$work/diagramgen" validate "$project/models/$model" >/dev/null
  done
  "$work/foundrygen" plan --project "$project" --foundry "$FOUNDRY"
  "$work/foundrygen" generate --project "$project" --foundry "$FOUNDRY"
  "$work/foundrygen" check --project "$project" --foundry "$FOUNDRY"
  mkdir -p "$project/views"
  for period in week-2026-12-20 week-2026-12-27; do
    "$work/diagramgen" tesserae-view "$project/models/dashboard-$period.json" \
      > "$project/views/$period.json"
    "$NODE" "$TESSERAE/bin/tesserae.js" "$project/views/$period.json" \
      > "$project/views/$period.html"
  done
  python3 "$script_dir/check_pack.py" --pack "$pack_dir" --project "$project"
}

first="$work/first/project"
second="$work/second/project"
build_project "$first"

# A changed source with the old literal pin must fail before model projection.
mkdir -p "$work/fault-pack/source"
cp "$pack_dir/source/facts.json" "$work/fault-pack/source/facts.json"
cp "$pack_dir/source/source-pin.json" "$work/fault-pack/source/source-pin.json"
python3 - "$work/fault-pack/source/facts.json" <<'PY'
import json
import sys
from pathlib import Path
path = Path(sys.argv[1])
facts = json.loads(path.read_text(encoding="utf-8"))
facts["periods"][0]["ci"]["passed"] += 1
path.write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
PY
if python3 "$script_dir/project_models.py" --pack "$work/fault-pack" \
    --project "$work/fault-project"; then
  echo "expected stale source pin refusal" >&2
  exit 1
fi
test ! -e "$work/fault-project/models"

# The independent literal acceptance rejects a valid but wrong requeue edge.
cp -R "$first" "$work/fault-project"
python3 - "$work/fault-project/models/process.json" <<'PY'
import json
import sys
from pathlib import Path
path = Path(sys.argv[1])
model = json.loads(path.read_text(encoding="utf-8"))
next(flow for flow in model["flows"] if flow["id"] == "F5")["to"] = "Build"
path.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
PY
if python3 "$script_dir/check_pack.py" --pack "$pack_dir" \
    --project "$work/fault-project"; then
  echo "expected independent relationship refusal" >&2
  exit 1
fi

# Native check detects stale bytes and leaves them untouched.
stale="$first/generated/dashboard-week-2026-12-20/dashboard.html"
before=$(python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$stale")
printf '\n' >> "$stale"
mutated=$(python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$stale")
set +e
"$work/foundrygen" check --project "$first" --foundry "$FOUNDRY" >/dev/null 2>&1
status=$?
set -e
after=$(python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$stale")
test "$status" -eq 3 || { echo "expected stale status 3; got $status" >&2; exit 1; }
test "$mutated" = "$after"
test "$before" != "$after"
"$work/foundrygen" generate --project "$first" --foundry "$FOUNDRY" >/dev/null
"$work/foundrygen" check --project "$first" --foundry "$FOUNDRY" >/dev/null

build_project "$second"
diff -r "$first/generated" "$second/generated"
diff -r "$first/views" "$second/views"
echo "PASS: stale output was rejected without repair; clean replay bytes match"
printf 'PASS: review files are in %s\n' "$first"
