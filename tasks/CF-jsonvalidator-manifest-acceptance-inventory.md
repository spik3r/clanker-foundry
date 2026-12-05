---
id: CF-jsonvalidator-manifest-acceptance
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Verify the complete generated JSON validator manifest

## Implementation claim

Change only `modeling/jsonvalidator/verify/acceptance_test.go` and
`modeling/jsonvalidator/verify/typescript.mjs`. In both independent
acceptance suites require the exact ordered Go and TypeScript artifact
inventory, matching declared lengths, and matching SHA-256 digests.

Use disposable mutations to prove the prior false pass and the new rejection.
Keep the frozen corpus, generated artifacts, regeneration checks, generator,
profile, interfaces and CI workflows unchanged. No deployment.
