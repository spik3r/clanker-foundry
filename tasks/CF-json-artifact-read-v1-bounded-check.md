---
id: CF-json-artifact-read-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Limit reads of existing JSON validator outputs during drift checks

## Implementation claim

Byte owns this task record, `modeling/jsonvalidator/cmd/jsonvalidator/main.go`,
`modeling/jsonvalidator/cmd/jsonvalidator/main_test.go` and its own new
immutable Project Memory records. Base main is
`b63b1eb959a8342dff37b7b896fe0d9af972dca6`. Prior compiler and shared
generator claims have complete frontiers. Preserve their records.

The check command currently reads the entire existing regular file even
when the expected artifact is small. Read at most the expected length
plus one byte. Compare exact bytes and preserve existing errors, drift
diagnostics, exit codes and read-only behaviour. Leave other generators,
model handling, output paths, generated files and dependencies unchanged.

Check consumption with short, exact and oversized inputs, including a
matching prefix and read errors. Exercise the native generate and check
commands and confirm no repair of changed, missing or linked artifacts.
Run the JSON validator and generator contract race tests, vet and formatting,
TypeScript acceptance, saved fixture parity, pack validation and committed
Project Memory verification. Keep the result local for independent review.
