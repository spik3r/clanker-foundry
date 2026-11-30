#!/usr/bin/env bash
# Run from modeling/lifecycle; stdout is the review HTML.
set -euo pipefail
export GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOWORK=off GOENV=off GOFLAGS=
test "$(go env GOVERSION)" = go1.27.3
test -f tutorial/model-v2.json
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
root=$PWD
go build -o "$scratch/foundryreview" ./cmd/foundryreview
go build -o "$scratch/modelc" ./cmd/modelc
go build -o "$scratch/acceptance-v1" ./cmd/modelacceptance
mkdir "$scratch/candidate"
cp -R . "$scratch/candidate/"
(
 cd "$scratch/candidate"
 cp tutorial/model-v2.json examples/lifecycle.json
 "$scratch/modelc" validate >&2
 "$scratch/modelc" generate >&2
 "$scratch/modelc" check >&2
 # The generated copy is not a Git checkout; do not stamp ambient Git metadata.
 go build -buildvcs=false -o "$scratch/acceptance-v2" ./cmd/modelacceptance
)
request() {
 python3 - "$1" "$2" "$3" <<'PY'
import json, pathlib, sys
manifest, model, suite = (pathlib.Path(p).read_bytes().decode("utf-8") for p in sys.argv[1:])
print(json.dumps(dict(formatVersion="lifecycle-acceptance-authoring-request/v1", mode="replay", manifest=manifest, model=model, suite=suite)))
PY
}
replay_status=0
replay() {
 local runner=$1 output=$2 status
 shift 2
 request "$@" > "$scratch/request.json"
 if "$runner" < "$scratch/request.json" > "$output"; then
  return 0
 else
  status=$?
 fi
 # Native exit 1 carries a stale or mismatched report, not a pass.
 if [ "$status" -ne 1 ]; then
  return "$status"
 fi
 replay_status=1
}
replay "$scratch/acceptance-v1" "$scratch/before.json" \
 tutorial/manifest-v1.json examples/lifecycle.json tutorial/suite-v1.json
replay "$scratch/acceptance-v2" "$scratch/after.json" \
 tutorial/manifest-v2.json tutorial/model-v2.json tutorial/suite-v2.json
cd "$root"
"$scratch/foundryreview" --tutorial "$scratch/before.json" "$scratch/after.json" > "$scratch/review.html"
cat -- "$scratch/review.html"
exit "$replay_status"
