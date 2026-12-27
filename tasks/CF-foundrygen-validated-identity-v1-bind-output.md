---
id: CF-foundrygen-validated-identity-v1
status: in-progress
owner: Byte (Foundry coordinator delegation)
repositories: [spik3r/clanker-foundry]
---

# Bind successful generator output to the validated model

## Implementation claim

Require full equality with the model validation identity before a successful
check can certify an output and before generation can install any requested
output. Preserve current drift and output custody rules. Exercise a disposable
faulty producer and an independent literal consumer. Keep the v1 contracts,
generator code, and generated schemas unchanged.

Scope: `modeling/foundrygen/run.go`,
`modeling/foundrygen/validated_identity_test.go`,
`modeling/foundrygen/README.md`, this task record, and new immutable Project
Memory source and event records. Verification uses fictional local fixtures.
