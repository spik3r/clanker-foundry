# Replay a scoped exception offline

This Python 3 example evaluates one fictional, already reviewed dependency
finding. It does not perform a scan, rewrite the finding, record a verified
closure, authenticate approval or authorize deployment.

```sh
cd examples/security-evidence
python3 -B -m unittest -v test_exception_replay
python3 -B exception_replay.py EXPECTED.json CANDIDATE.json
```

The test module shows both inputs. Keep the expected file independent of the
candidate. It supplies the fixed UTC clock, policy version, selected review
revision, protected approval records, maximum control age, observed control and
the reviewed snapshot SHA-256. The digest is over UTF-8 Python JSON with sorted
keys, ASCII escaping, compact separators and no trailing newline. Pin it from
the reviewed snapshot, not from the candidate file at evaluation time.
A candidate supplies only the snapshot and proposed decisions. The example
does not establish custody or authenticity of the expected file. It does not
take a raw scanner snapshot or replace the evidence replay.

The scope is an exact six-element tuple: advisory, ecosystem, package, one
exact version, service and environment. Only npm qualifies. A checked-in
candidate or a proposal alone cannot approve an exception. The currently
selected authority must be approved and match the candidate decision,
including its expiry, approver, control and fallback. Simultaneous exact-scope
records cause a refusal rather than relying on list order. Approval starts
at its timestamp and stops at expiry. Current matching verified control is
required; missing, changed, revoked, stale or future control does not qualify.
Incomplete evidence and unresolved advisory aliases do not qualify either.

Exit 0 means a decision was evaluated, not that a waiver was applied. The
JSON provides the outcome, specific reason and the unchanged unresolved
finding scope when the reviewed snapshot matches. A digest mismatch withholds
the unreviewed scope; do not project refusals into authoritative reports. Exit 2
means malformed input. The local fixture accepts no
network input, uses a per-file cap of 1,000,000 bytes, bounds decision lists at
100, and invokes no external process. A maintained policy adapter, independent
review authentication and Go/TypeScript parity are future work.
