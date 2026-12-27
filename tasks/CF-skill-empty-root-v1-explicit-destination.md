---
id: CF-skill-empty-root-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Refuse an empty destination in the selected skill installer

## Implementation claim

Byte owns only `scripts/install-skills.py`, `tests/test-install-skills.py`,
this task record and its own new immutable Project Memory source and events.
Base main is `9c7e84405317750c429b038c2223a530367cf77e`.
The standalone installer task is completed. The visual skill onboarding
claim covers its guide. Leave that guide and existing records unchanged.

In a disposable project, an empty quoted root argument resolved to the
working directory. Apply created both clients' links there and check then
reported success. Reject the empty argument before path conversion in both
scopes. Keep explicit dot, valid paths with spaces and omitted user roots
working. No Stow, global setup, skill content, runtime or workflow changes.

Exercise the actual CLI with disposable roots. Check preview, apply and
verification against empty and explicit destinations, including a directory
with valid links. Run the standalone installer tests, pack validator and
committed Project Memory validation. No personal installs or claims about
client discovery.
