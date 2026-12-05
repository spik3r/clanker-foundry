---
id: CF-bound-replay-receipt
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Verify the retained bound replay receipt

## Implementation claim

Change only `modeling/lifecycle/consumerintegration/testdata/adapter.go.txt`
and the task's Project Memory records. In the external consumer proof, check
that the retained bound scenario report matches the independently checked
frozen replay, and compare the outer manifest, raw suite and canonical scenario
identities with the existing frozen expectations.

Run the complete offline consumer integration on Go 1.27.3. Use a disposable,
bound-only source-digest alteration to show that the old test misses the change,
that both generated consumers reject it with the new check, and that intact
source passes. Do not change production code, generated files, fixtures,
expected results, other consumers, or workflows.
