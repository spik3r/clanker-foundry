---
id: CF-memory-visible-claim-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Require visible text in new Project Memory claims

## Implementation claim

Byte owns only the Project Memory claim parser, its CLI and committed
validation integration, the existing Project Memory CLI regression tests,
FORMAT.md, this task record and its own immutable records. Base main is
2cc7066be7d6e5a2c53f94b150d1be29a818cfcd.

Reject a claim section containing only HTML comments and whitespace when it
is newly registered or used for fresh work and completion. Preserve visible
claims with comments, exact raw digest bytes, heading boundaries and all
historical source and event bytes. Keep historical validation compatible.

Exercise the actual CLI with invented Git repositories, run both Project
Memory suites and pack validation, and validate the committed change against
exact main. Verify compatibility with committed historical evidence, then
preserve the tested local commits in a verified Library Git bundle.
