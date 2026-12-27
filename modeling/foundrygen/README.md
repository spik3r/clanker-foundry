# foundrygen

`foundrygen` is the project entrypoint for Foundry generators. A repository that
uses generated code lists its outputs in one file, `foundry.json`. Three commands
then do the work:

- `plan` previews which outputs would be created, replaced or left alone;
- `generate` rebuilds every declared output;
- `check` fails when any output differs from what its model generates.

It builds each generator from a Foundry checkout and runs it through the
[generator contract](../CONTRACT.md) (`validate`, `generate`, `check`). It has
no generator logic of its own and uses only the Go standard library.

The [security report example](../diagram/SECURITY-REPORT.md#use-the-project-pipeline)
shows how to include generated Word, Markdown and PDF reports in a project.

## Project file

`foundry.json` sits in the project root:

```json
{
  "projectVersion": "foundry-project/v1",
  "foundry": {"revision": "0123456789abcdef0123456789abcdef01234567"},
  "outputs": [
    {"generator": "tuic", "model": "design/browser.json", "out": "internal/browser"}
  ]
}
```

- `foundry.revision` is the 40-digit lowercase git commit of the Foundry
  checkout whose generators the project uses.
- `outputs` holds 1 to 64 entries. `generator` must be an id in the checkout's
  [registry](../gencontract/generators.json).
- `model` and `out` are relative paths with `/` separators, inside the project.
  They may not be absolute, empty, contain `.` or `..` segments, or contain
  backslashes.
- No two `out` paths may be equal or nested. An `out` may not equal or contain
  any `model` path or `foundry.json`.
- Existing filesystem identities are checked too, so a case or Unicode spelling
  alias cannot let an output replace an input's ancestor or another output.
  These checks read metadata and create no probing files. They use existing
  objects; aliases between nonexistent names have no identity to compare.
  Generation repeats the check before each output write, so an alias revealed
  by an earlier write refuses the later one. Earlier outputs may already have
  been written when this happens; a plan remains an observation.
- Existing model and output path components within the selected project must not
  be symlinks.
- The file is decoded strictly: unknown keys, duplicate keys, wrong types,
  trailing data and sizes over 64 KiB are refused.

Both the project file and registry must be valid UTF-8. Any surrogate escapes
in JSON strings must form valid pairs. Malformed Unicode is refused before
decoding can replace it with U+FFFD and select a different path. Literal or escaped U+FFFD,
valid surrogate pairs and ordinary Unicode paths remain allowed. Path spelling
is not normalized.

The registry is `modeling/gencontract/generators.json` in the selected Foundry
checkout and is limited to 1 MiB. Its field handling differs from the strict
project file: unknown fields undergo the Unicode check above before being
ignored. For repeated known string fields, a later string value replaces an
earlier value; null does not overwrite strings, and invalid types may be
refused. Generator IDs must still be valid and unique across registry entries;
repeating an ID in two entries is refused.

## Commands

```sh
foundrygen plan     --project DIR --foundry CHECKOUT [--unpinned]
foundrygen check    --project DIR --foundry CHECKOUT [--unpinned]
foundrygen generate --project DIR --foundry CHECKOUT [--unpinned]
```

CLI root paths are resolved through the filesystem before lexical cleanup. For
example, if `alias` points to `physical/child`, `alias/../chosen` selects
`physical/chosen`, not the lexical sibling `chosen`. Terminal and ancestor root
aliases remain allowed. Relative roots use the current directory; an empty
`--project` value keeps the current-directory behavior. Missing intermediate
components and a regular-file component followed by `..` are refused rather than
cleaned into a different directory. This applies to both root options for all
three commands. It does not relax the model/output path rules above. Resolution
is an ordinary observation, not a lock or a guard against concurrent replacement.

`--project` defaults to `.`. `--foundry` is required. There are no other
arguments.

All three commands load the project file and the checkout's registry, check the pin,
and build each needed generator once into a private temporary directory with
`go build` in module mode (`GOWORK=off`, `GOFLAGS=-mod=readonly`). A parent
`go.work` or an inherited `GOWORK` setting cannot replace the module
dependencies selected by the checkout. The caller's other Go settings, including
its toolchain, caches and proxy, still apply. Generators run with an empty
environment and a 60 second limit.

Successful generator responses must use the exact compact identity line from
the contract: four string members in order and one final newline. Trailing
data, duplicate or missing members, wrong types and extra whitespace fail with
exit 1.

`check` runs the generator's `check` for every output and reports all of them.
Drift lines are printed to stderr with the output path in front:

```text
internal/browser: drift: modified view.go
```

Before reporting success for an output, `check` confirms its full generator
identity against `validate` for the model. On success it prints
`ok OUT GENERATOR CANONICAL_SHA256` per output. It never writes inside the project.

`generate` validates every model first, so one bad model changes nothing. Then,
per output:

- if `check` passes and its full identity matches validation, the output is
  left alone (`unchanged`);
- if `OUT` does not exist, it is generated (`generated`);
- an existing output with drift is replaced (`regenerated`) only if its prior
  `foundry-manifest.json` is a valid v1 manifest of at most 1 MiB for the
  configured generator and the profile reported by model validation. The tree
  may contain only the manifest, declared regular files, and their real ancestor
  directories. Declared files may be missing or edited. Generator version and
  model changes within the same generator and profile still regenerate;
- invalid inventories, undeclared entries, symbolic links and special files
  are refused. A preflight refusal leaves every project output untouched. There
  is no override to discard undeclared entries. Keep hand-authored acceptance
  suites outside generated output directories.

Pending outputs are staged in temporary directories on their destination
filesystems. Both `generate` and the staged `check` must report the same full
identity as `validate`. An identity disagreement returns exit 1 before any
output is installed or destination parent created. Once all staging checks
pass, outputs are installed in order. An installation failure can leave
earlier installations in place. Any output moved aside is restored where
possible, and the message names any leftover directory. The prior inventory
is checked again before replacement. To switch generator or profile, choose a new output path or move
the old output aside before generating. Foundry does not migrate an existing
output automatically. The manifest is a trusted inventory declaration. It
cannot authenticate the generator's authorship, the project or the destination,
or distinguish a copied manifest with the same generator and profile. Use a
trusted single-writer project directory because these checks do not lock the
tree against concurrent changes.

Output lines are `generated|regenerated|unchanged OUT GENERATOR CANONICAL_SHA256`.
On a command failure stdout is empty. Delivery failures are the exception:
a failed or short stdout write returns exit 1 and attempts the fixed diagnostic
`foundrygen: output write failed`. Already accepted stdout bytes may remain,
and generated artifacts are not rolled back.

Buffered warnings and diagnostics are delivered before stdout. If an otherwise
successful command cannot deliver a nonempty warning, it returns exit 1 before
attempting stdout and attempts `foundrygen: diagnostic write failed` on stderr.
An existing refusal, drift or failure code is preserved if only diagnostic
delivery fails. Empty writes are skipped. A broken stderr cannot be relied on
to carry the fallback diagnostic.

## Preview before generation

`plan` uses the same preflight as `generate`: it validates every model, checks
output ownership and classifies existing output with the generator's `check`.
It writes no project outputs or output parent directories and never invokes
`generate`. It still builds the generators into a temporary directory, so Go's
build cache may change. A trusted Foundry checkout is required, just as for
`check` and `generate`.

Success returns one JSON document, in declared output order:

```json
{
  "planVersion": "foundry-plan/v1",
  "outputs": [{
    "action": "create",
    "generator": "tuic",
    "model": "design/browser.json",
    "out": "internal/browser",
    "identity": {
      "contract": "foundry-generator/v1",
      "profile": "record-browser/v1",
      "sourceSHA256": "<64 lowercase hexadecimal digits>",
      "canonicalSHA256": "<64 lowercase hexadecimal digits>"
    }
  }]
}
```

The actions are `create` for an absent output, `replace` for an owned output
with drift, and `unchanged` when check passes with the validated identity.
A valid plan exits 0 even when it contains changes. Invalid models, unowned
outputs and other failures produce
no JSON on stdout; diagnostics and exit codes follow `generate`.

This is an observation, not a saved execution plan or permission to overwrite
files. It does not list per-file edits, guarantee generation will succeed, or
lock project inputs. Run `generate` to apply changes; it repeats the preflight
against the current files. Review generated changes before committing them.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Everything passed or was written. |
| 1 | Failure: build, I/O, timeout, or a generator error. |
| 2 | Refused: usage, bad project file, pin mismatch, bad model, unowned `OUT`, symlinked path. |
| 3 | `check` only: at least one output drifted and nothing else went wrong. |

When outputs end differently, 2 wins over 1, and 1 over 3.

## The pin and `--unpinned`

Without `--unpinned`, `git -C CHECKOUT rev-parse HEAD` must equal
`foundry.revision`, and
`git status --porcelain --untracked-files=all --ignored=matching -- modeling`
must print nothing.
Untracked files under `modeling/` are checked even when Git is configured to
hide them with `status.showUntrackedFiles=no`. This ties the generated bytes
to a reviewed Foundry commit. A mismatch is a refusal (exit 2).

These Git commands do not inherit repository-location variables such as
`GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` or `GIT_OBJECT_DIRECTORY`. Git
applies them before `-C`, so keeping them would let a Git hook or another
Git-launched process redirect the check to a different checkout. `--foundry`
always selects the repository that is inspected. Other inherited Git settings
still apply.

Ignored files and directories under `modeling/` are also refused: Go can compile
ignored source and embed ignored data, so ordinary clean status does not prove
the build uses only reviewed inputs. This includes installed Node verification
dependencies. Use a separate clean Foundry checkout for pinned consumer commands
if your development checkout holds those dependencies. The check does not remove
files or alter ignore rules. Ignored content outside `modeling/` is allowed.

Tracked files under `modeling/` must not carry Git's `assume-unchanged` or
`skip-worktree` flags, even when their current bytes match. Those flags can hide
local changes from status, so pinned checks require an ordinary full modeling
checkout. Sparse modeling checkouts are refused. A flag rejection leaves the index and
flags alone; review the files before removing a flag yourself. Incomplete
tracked-file metadata, including a listing that reaches the 1 MiB capture limit,
is a failure rather than evidence of a clean checkout.


`--unpinned` skips both checks and prints a warning on stderr. It is for local
development against a working copy, and for this repository's own tests, which
use the repository itself as the checkout. Do not use it in CI for a consuming
project.

## CI example

For a consuming repository, in `.github/workflows/foundry.yml`. Replace
`REVISION` with the same commit as `foundry.revision`. Pin the action
references to commit SHAs as you do elsewhere.

```yaml
name: foundry-drift
on: [push, pull_request]
permissions:
  contents: read
jobs:
  drift:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - uses: actions/checkout@v4
        with:
          repository: spik3r/clanker-foundry
          ref: REVISION
          path: .foundry
          persist-credentials: false
      - uses: actions/setup-go@v6
        with:
          go-version: '1.27.4'
          cache: false
      - name: Build foundrygen
        working-directory: .foundry/modeling/foundrygen
        run: go build -o "$RUNNER_TEMP/foundrygen" ./cmd/foundrygen
      - name: Check generated output
        run: '"$RUNNER_TEMP/foundrygen" check --project . --foundry .foundry'
```

The pin check compares the side checkout's `HEAD` with `foundry.revision`, so a
stale revision in `foundry.json` fails the job. Do not commit `.foundry/` in the
consuming repository; the job only needs it on the runner.

## Limits

- It does not review models. A model is whatever the generator's `validate`
  accepts.
- It does not build or test generated code. `check` compares bytes only.
- It trusts the generator source at the pinned revision. Isolation comes from
  the [contract](../CONTRACT.md) and review of that source, not from this tool.
- A manifest is an integrity record, not an approval.

Run its own tests with Go 1.27.4:

```sh
cd modeling/foundrygen
go test -race -count=1 ./...
```
