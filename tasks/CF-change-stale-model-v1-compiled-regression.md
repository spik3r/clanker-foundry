---
id: CF-change-stale-model-v1
status: in-progress
owner: Foundry stale-model regression contributor
repositories: [spik3r/clanker-foundry]
---

# Refuse a changed model with unchanged reviewed evidence in the compiled command

## Implementation claim

This claim covers issue #305 from base main
`5cfc87629f4383bbfa5e966dcc67e31927b821af`.
Exact paths, plus this task's new immutable Project Memory records:

- tasks/CF-change-stale-model-v1-compiled-regression.md
- modeling/lifecycle/internal/operatorcli/change_stale_model_test.go

It does not take over or change the claim in
`CF-change-entrypoint-v1-file-preserving-rehearsal.md`. That contributor still
owns `change_contract_test.go`; this task calls its helpers and does not edit it.
Product code, fixtures, schemas, CI and other task records are excluded. A product
defect found by the test is reported, not fixed here.

## Intended result

Add one regression that runs the compiled `foundry change execute` and
`modelchangerehearsal execute` commands. Change the fictional ParcelSeal actor
guard from Courier to Relay, derive the candidate digest with `modelpatch`, and
keep the reviewed candidate suite and manifest bytes unchanged. Require exit 1,
a stale model binding, a current suite binding, no execution on either side and
identical output from both commands. Check that the edited model is valid, so the
stale binding is the only reason for refusal. Keep the existing intact positive
and stale-suite negative unchanged.

## Acceptance

Show that the test fails when the model binding check is disabled locally, then
restore that check. Run gofmt, vet and the full lifecycle race tests on Go 1.27.3,
the repository validator and committed Project Memory validation.
