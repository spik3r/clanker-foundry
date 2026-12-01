---
id: CF-quickstart-report-prerequisites
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Separate report starter prerequisites from the validator pin

## Implementation claim

Change only `quickstart.md` and additive Project Memory records for this task.
In section 2, add one sentence after the linked report alternative explaining
that the report starter needs a separate clean Foundry checkout containing the
linked guide and examples, with Go 1.27.4 on PATH. The older checkout and
Go 1.27.3 apply to the validator tutorial. Keep the existing link, commands,
pins, guide content, templates, generator and workflows unchanged.

Check the existing link and anchor against the report guide, confirm the linked
guide is absent at the validator pin, and verify a one-sentence prose diff.
Run the repository pack validator and verify exact committed coverage.
