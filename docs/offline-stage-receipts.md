# Offline stage receipts: review proposal

An offline receipt can match an independently prepared candidate and still
be unauthenticated. It is not approval, proof that a command ran, or grounds
for promotion. This proposal adds no runtime schema, check or policy.

## Inputs and decisions

- Freeze **expected** candidate identity and required stage inventory outside
  the packet under review. Refuse an empty trusted stage inventory. Derive
  repository, object format, head, base and
  tested commit/tree from the selected candidate. For a synthetic merge, record
  the exact tested merge commit and tree separately, independently bound to
  the expected head and base. The source head, a matching tree alone or a
  self-reported parent list does not prove which merge was tested. Bind stage
  producer, Foundry revision, executable and actual toolchain, model, manifest,
  suite, policy and built artifact digests as applicable. Compare independently
  frozen bytes rather than copying hashes from the packet.
- An **observed** stage describes the recorded outcome, exit and evidence
  reference. Check its identity and evidence bytes; retain the generator
  manifest as file inventory. For logs whose contents were not knowable
  beforehand, verify the observed digest against actual evidence bytes and
  retain the declared outcome separately. Do not expect an invented log hash
  in the trusted candidate policy or infer behaviour from log prose.
- Keep recorded outcome, identity/bytes match, authentication and policy
  verdict independently inspectable. Externally derived expectations select
  required stage slots. Duplicate or unknown stages and inconsistent exits
  are refused; missing and skipped do not count as passing. An unsigned exact
  match is still unauthenticated and promotion remains not evaluated.

The existing [receipt verifier](consumer-pipeline-gates.md#reject-a-passing-receipt-from-the-wrong-build)
continues to check independent byte inventories. It accepts a correctly hashed
nonempty log whether it records success, failure or skip. Its exit status is
not the stage outcome, and unlisted neighboring files satisfy no evidence
requirement. A typed v1 packet must supply an explicit stage outcome and exit
and refuse unknown packet fields. A later parser must define strict input
bounds, version handling and per-stage field applicability. A
separately approved signing and promotion policy must bind signer, workflow,
subject, source and policy freshness. No renderer projection is specified here.

## Synthetic acceptance matrix

Run from this repository with Python 3:

```sh
python3 docs/fixtures/offline-stage-receipt-matrix.py
```

| Case | Offline result | Promotion |
| --- | --- | --- |
| Independent identities match; both required stages record exit 0 | Match, unauthenticated | Not evaluated |
| Candidate, head, base, tree or another identity differs even though tests passed | Mismatch; recorded pass remains inspectable | Not evaluated |
| Expected stage fails, skips or is missing | Not qualified; keep the states distinct | Not evaluated |
| Duplicate stage, unsupported stage or inconsistent exit | Refuse malformed packet | Not evaluated |

The fixture uses fictitious identifiers and synthetic evidence values. Its
`log` field represents an independently verified fixture digest; it does not
suggest how to predict a real log before a stage runs. It checks the result
logic, not JSON decoding, Git object ancestry, actual evidence bytes, stage
execution or signing.
