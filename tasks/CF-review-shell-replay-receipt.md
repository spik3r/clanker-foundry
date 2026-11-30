---
id: CF-review-shell-replay
category: modeling
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
depends_on: [CF-review-fail-stop]
credentials: GitHub repository write access for pull requests
---

# Retain reviewed failure HTML from the offline tutorial command

## Implementation claim

Byte owns the offline tutorial shell and accompanying reviewer guidance.
Retain a complete HTML page when a native replay exits with a usable negative
receipt, without changing the nonzero verdict. Do not render hard or invalid
inputs, and clean up intermediate receipts on exit. Prove unchanged happy
output, real failure output and process diagnostics with the existing fictional
tutorial on the pinned toolchain. Renderer, model, runner, schema, workflow,
authentication, deployment and promotion remain outside the change.
