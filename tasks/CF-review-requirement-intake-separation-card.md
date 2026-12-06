---
id: CF-review-requirement-intake-separation
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Keep tutorial requirement and intake evidence separate

## Implementation claim

Byte owns this record and `modeling/lifecycle/cmd/foundryreview/tutorial.go`
and `modeling/lifecycle/cmd/foundryreview/main_test.go`. Remove the fixed
intake question assertion from the requirement card. Keep the unlinked
acceptance statement, and keep the native intake report authoritative for
open and removed questions. Do not change the fixtures, evidence payloads,
generic consumer packets, replay status, model, or generator.

Test current HTML with an independent card assertion and verify the native
report still contains the stock question. Run the actual tutorial on stock,
removed, and replaced question inputs in scratch. Run focused lifecycle,
pack and committed Project Memory checks.
