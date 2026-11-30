---
id: CF-vuln-snapshot-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Normalize a dependency vulnerability snapshot

**Priority P0 · Size M.** Part of the [security and GitOps plan](../docs/security-gitops-pipeline-plan.md).

Build a bounded offline adapter for the JSON output of one pinned
[OSV-Scanner release](https://google.github.io/osv-scanner/output/#return-codes)
and one npm lockfile format. Pair the export with a collector record that names
the consumer revision, lockfile digest, scanner binary, protected scan
configuration and advisory database identity, coverage, collection time and
result. Emit a versioned JSON snapshot with canonical ordering, exact package
versions, advisory IDs, occurrences, coverage status and safe evidence
references. Preserve raw input hashes beside
the canonical hash. Keep package scopes distinct across services or lockfiles.

Acceptance:

- Two record orders produce equivalent canonical facts. Duplicate observations
  collapse while different dependency occurrences and evidence references remain.
- An unresolved alias collision, unknown input version or unrecognized severity
  is surfaced without silently deleting findings or reducing severity.
- Fixtures distinguish a completed scan with findings, a complete in-scope
  zero-finding scan, no packages found, and collection errors. Absent,
  truncated, partial or stale evidence cannot imply zero. Candidate/base
  mismatch has an explicit reason.
- Malformed, duplicate-key and oversized fixtures are refused with safe errors.
  Fixtures use synthetic advisories and contain only the declared fields.

The adapter consumes captured files. Scanner provisioning and shared CI logs
belong to the consumer. SARIF and additional ecosystems can follow a real need.

## Implementation claim

Deliver the bounded synthetic first slice: pinned source evidence for OSV-Scanner v2.7.1, a paired npm v3 lockfile and JSON captures, and tests of fixture integrity and the distinction between measured zero and no/packages or collection failure. Do not add a production normalizer, live scans or workflows in this slice. Remaining alias, completeness and policy acceptance stay open.
