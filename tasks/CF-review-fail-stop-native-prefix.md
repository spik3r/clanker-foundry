---
id: CF-review-fail-stop
category: modeling
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
depends_on: []
credentials: GitHub repository write access for pull requests
---

# Show native fail-stop replay in offline acceptance review

## Implementation claim

Byte owns the bounded offline lifecycle tutorial handoff. Render the executed
prefix in a well-bound native replay receipt that ends at its first mismatch;
show the observed mismatch as divergent and the unexecuted suffix as not-run.
Preserve strict source, model, manifest and literal binding and reject invalid
prefixes. Validate both tutorial revisions, including an actual disposable
runner that diverges, and leave the generic consumer packet, renderer schema,
workflow and deployment unchanged. This does not authenticate execution or
authorize promotion.
