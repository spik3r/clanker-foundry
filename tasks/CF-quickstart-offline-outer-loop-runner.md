---
id: CF-quickstart-offline-outer-loop
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Replay the Quickstart validator's existing independent checks offline

## Implementation claim

Add an opt-in executable runner at `examples/quickstart-behaviour/run-offline.sh`
and update `examples/quickstart-behaviour/README.md` to invoke it. Move the
existing fictional Go and TypeScript literal acceptance inputs and model-change
steps into the runner, preserving their meaning and avoiding duplicate copies.
Leave the Quickstart's initial project walkthrough and model unchanged.

Require an already available, detached, clean Foundry checkout at
`d5f848b736fd616b016de79e057252bf92a2c348`, Go 1.27.3, Node 24,
and the existing fictional initial input. Refuse missing or mismatched
prerequisites before executing generated code. Build only from the pinned local
source; run generation, drift checks and acceptance in disposable scratch with no
fetch, install, credential, network requirement or edits to the supplied
checkout and inputs.

The unchanged old model and deliberately wrong revised model must each generate
and pass drift checking, but fail the designated frozen behavioural expectations.
The correct model change must pass the existing Go and TypeScript checks.
Report incomplete coverage honestly if a toolchain is unavailable; in particular,
another Node major is not a canonical TypeScript pass.

No generator, model profile, default Quickstart, hosted workflow, consumer site,
browser, deployment, or runtime activation change. This is a fictional CLI
exercise, not a product or human acceptance result.
