---
id: CF-doc-html-diagram-downloads
status: in-progress
owner: Foundry documentation contributor
repositories: [spik3r/clanker-foundry]
---

# Offer full-size diagrams in offline HTML

## Implementation claim

Change only skills/documentation-pipeline/scripts/docgen.py,
skills/documentation-pipeline/tests/test_docgen.py and
skills/documentation-pipeline/README.md, this claim and fresh Project Memory evidence.
Add a default-off HTML export option for native downloads of validated original
diagram bytes. Preserve preview, caption and navigation. Hide only the new links
in browser print. Use the existing diagram kind, no model or other format change.
Require offline keyboard/download and exact image checks, record added size and
browser limits. Do not edit site, Tesserae, book exporters or publication settings.
