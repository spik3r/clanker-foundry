# Independent acceptance: weekly progress pack

This checklist was authored from `source/brain-dump.md` and `source/facts.json`
before any profile model or generated output. It is the literal review target;
the models and renderers must not redefine it.

The source identity is the SHA-256 of the exact UTF-8 bytes of
`source/facts.json`, stored in `source/source-pin.json`. A changed source with
the old pin must be refused before projection. Updating the pin is a new review
of source, not an automatic regeneration step.

## Source invariants

For the week ending 20 December 2026:

- CI runs: 18 total = 14 passed + 3 blocked + 1 awaiting evidence.
- Deployments: 6 planned = 4 successful + 1 rolled back + 1 in window.
- Alerts: 7 paged = 6 acknowledged within 15 minutes + 1 late.
- Work states: API schema replay Complete; Canary expansion Blocked; HTML
  report export In progress.

For the week ending 27 December 2026:

- CI runs: 21 total = 17 passed + 2 blocked + 2 awaiting evidence.
- Deployments: 7 planned = 5 successful + 0 rolled back + 2 in window.
- Alerts: 5 paged = 5 acknowledged within 15 minutes + 0 late.
- Work states: API schema replay Complete; Canary expansion In progress;
  HTML report export Complete.
- Both periods use the same dashboard/report template. The second period
  reflects booked test capacity, not a completed canary expansion.
- The periods are separate snapshots. The source does not establish stable
  queue coverage or counting rules, so reports do not mark measures comparable
  or calculate week-over-week changes.

## Architecture and process expectations

- The architecture has exactly the seven components named in the source.
- Its directed links are Work Queue → CI Workers → Artifact Store → Release
  Gate → Canary Service → Telemetry → Release Operator → Work Queue.
- The profile has no `queue` node kind. Work Queue is represented as a `store`
  solely as a logical queue boundary; this does not claim a physical storage
  implementation.
- The process starts with request submission, builds and tests, then reaches a
  gate. The `no` branch returns to the work queue and explicitly re-enters
  request submission; the `yes` branch deploys to canary, observes telemetry,
  and ends at an operator continue/rollback decision. No branch may skip the
  gate.

## Projection checks

- Each dashboard and report period shows the exact values above, including
  alerts paged, acknowledged within 15 minutes, and late. Unknown or absent
  measures remain unknown; the pack adds no SLO, customer or impact estimates.
- HTML contains the exact operational values and work statuses. Word has
  editable native tables/headings. PDF text and page geometry are inspected.
- Native model validation, generation and `check` pass from a fresh temp
  project pinned to the recorded Foundry revision. The Tesserae view uses the
  recorded consumer revision and preserves the same dashboard values.
- Mutating the source/model without regenerating is rejected as stale. A
  deliberate relationship mutation is rejected by the independent process
  expectations even if the mutated model is valid.
- Regeneration in a second clean project yields matching output bytes for the
  native bundles and the same semantic facts for PDF/Word output.

## Limits

The profile set emits one diagram bundle at a time. The pack does not imply a
checked multi-figure report attachment, a live deployment, Google Docs import,
or accessibility conformance. Flexgo is recorded as the pinned terminal
consumer boundary but is not used because this pack has no terminal UI.
