# Offline npm/OSV pilot: acceptance matrix
Synthetic fixture, not an approved schema or implemented gate. One consumer fixture, npm package-lock version 3, one exact scanner build. No network access in the adapter; no package installation or scanner invocation.

| Captured JSON | Collector / lockfile | Expected |
| --- | --- | --- |
| Known fictional IDs, reordered arrays, duplicated observation | same expected source and package tuples | equal canonical facts, unequal raw hashes; preserve both lockfile paths if a tuple occurs twice |
| empty results | exact receipt, complete scope, exit 0, nonempty reconciled inventory | zero for this scope |
| empty results | exit 128 or empty/unsupported inventory | no packages, not zero |
| empty results | exit 127, missing/truncated JSON or stale receipt | evidence unavailable, not zero |
| finding | exit 0, wrong lockfile hash, wrong revision or stale receipt | inconsistent evidence, not a decision |
| finding | two versions with only one matching tuple | preserve only proven attribution; reject unmatched tuple |
| multiple IDs | incompatible alias groups | ambiguous, preserve IDs; no exclusion or severity downgrade |
| any | duplicate JSON member, oversize input, unknown major | safe refusal without printing raw subjects or filesystem paths |

Design issue: the documented OSV JSON has packages grouped by source and identifies tuples by ecosystem/name/version, but does not give every npm installation path. Bind exact source and tuple to independently parsed lockfile package keys; repeat occurrences without claiming the scanner separately identified each path. Test alias packages before including them; exclude ambiguous inventory from complete coverage. No direct equivalence between an empty JSON array and a completed zero scan. Distinguish source bytes from normalized fact bytes, and keep paths/records safe to display. A receipt is evidence supplied by a caller, not proof of scanner execution by the normalizer.

Source: https://google.github.io/osv-scanner/output/ (format and exit code descriptions). Before committing a schema, verify a fixed scanner release's source/fixture behavior for zero findings and package coverage; the unversioned docs alone are not a wire-format oracle.

## Verified producer pin: OSV-Scanner v2.7.1

Tag object 7f97ec2cfa6a4aab0e042fa67e40958774d1ab8b peels to 02f96a40691c2d155fdda799af436e111231e365. This is a source pin, not a digest for a built executable.

- [Source command](https://github.com/google/osv-scanner/blob/02f96a40691c2d155fdda799af436e111231e365/cmd/osv-scanner/scan/source/command.go#L151-L172) normalizes nil results to an array and converts missing packages to success if allow-no-lockfiles is enabled. Disallow that flag. Non-finding errors can have no stdout.
- [Exit classification](https://github.com/google/osv-scanner/blob/02f96a40691c2d155fdda799af436e111231e365/cmd/osv-scanner/internal/cmd/run.go#L110-L134) includes API failure (129) and invalid config (130). Both fail closed.
- [Finding policy](https://github.com/google/osv-scanner/blob/02f96a40691c2d155fdda799af436e111231e365/pkg/osvscanner/osvscanner.go#L395-L438) allows zero exit for only findings considered unimportant by the scanner. Require the protected all-vulns flag, but compare reported finding arrays anyway.
- [Result construction](https://github.com/google/osv-scanner/blob/02f96a40691c2d155fdda799af436e111231e365/pkg/osvscanner/vulnerability_result.go#L37-L74) only enumerates all extracted packages under all-packages; package overrides can remove observations before rendering. Protected configuration should exclude exceptions/overrides at capture. Apply separately reviewed exceptions downstream; the adapter must not infer them.
- [Wire model](https://github.com/google/osv-scanner/blob/02f96a40691c2d155fdda799af436e111231e365/pkg/models/results.go) includes experimental_config even when no experimental analysis is enabled. With report inventory required, a usable successful zero fixture contains a nonempty source and package results array with absent vulnerability arrays, not results: [].

Run `node examples/security-evidence/verify.mjs` from the repository root.
This is a fixture consistency check, not an adapter or coverage attestation.
The captures are handwritten with fictional advisory IDs and package names;
they are not recordings of an executed scanner. The paired lock is never installed.

## Replay supplied synthetic evidence

Python 3, standard library only. No scanner, package install or network.

From the repository root, run both the successful and refused examples:

```sh
(
  set -eu
  cd examples/security-evidence
  python3 -B -m unittest -v test_replay
  demo="$(mktemp -d)/snapshot"
  python3 -B write_demo_inputs.py snapshot "$demo"
  python3 -B replay.py "$demo/expected.json" "$demo/envelope.json" "$demo/lock.json" "$demo/stdout.json"
  # Only the captured bytes change here; do not refresh either expectation.
  status=0
  python3 -B replay.py "$demo/expected.json" "$demo/envelope.json" "$demo/lock.json" "$demo/changed-stdout.json" || status=$?
  test "$status" -eq 2
)
```

The first replay returns `reconciled` with a measured zero for fictional scope.
The second returns `stdout digest mismatch` and a null count. The writer only
copies synthetic test definitions into a new directory. Both the expected and
captured inputs are educational fixtures, not protected CI inputs or proof of
authority. Outside the example, supply the four files independently. The expected object contains lower-case
hex Git commit/tree, scanner/config/database and lock/envelope SHA-256 fields,
scope `package-lock.json`, UTC second `asOf` and integer `maxAgeSeconds` (up to
86400). The collector envelope contains the same commit/tree/scanner/config/
database/scope, exact lock/stdout SHA-256, contract
`osv-scanner/v2.7.1+npm-lock/v3`, UTC second `collectedAt` and integer `exit`.
The captured scanner's source path must match the fixture's canonical absolute
path `/fixture/package-lock.json`. See `test_replay.py` for the full shape.

Exit 0 and status `reconciled` mean the fixture's inputs agree and the supported
inventory reconciles; evidence missing, inconsistent or ambiguous returns exit 2
and no complete count. A reconciled count can be nonzero. Neither proves a clean
system or scanner execution. Protect expected inputs separately from candidate
data; deriving expectations from the candidate invalidates the check. A digest
does not authenticate the collector, parse the protected scanner configuration,
or sign a promotion decision. This is synthetic replay, not a production adapter.

Consumed JSON containers are type-checked. Where OSV groups are supplied, group
IDs must partition the observed IDs for that package and be present among the
group aliases. Orphan groups cannot certify zero; supported group-only aliases
are preserved. Distinct groups claiming the same alias withhold a complete count.

The replay reads at most 1,000,000 bytes per file. Before constructing output,
it caps alias propagation at 10,000 operations and caps projection at 10,000
combined facts, repeated aliases and repeated occurrence paths and at a
conservative 1,000,000-byte serialized-output estimate. An exceeded budget
returns exit 2, status `projection budget exceeded` and a null count, with no
partial facts. The cap cannot turn incomplete evidence into measured zero.
