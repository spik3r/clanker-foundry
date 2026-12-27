---
id: CF-class-visible-relation-endpoints-v1
status: in-progress
owner: Byte
repositories: [spik3r/clanker-foundry]
---

# Verify visible class relation endpoints

## Implementation claim

Byte owns one fictional class-diagram semantic test in
modeling/diagram/class/visible_relationships_test.go, this task record and
its own Project Memory metadata. Base main is
5cfc87629f4383bbfa5e966dcc67e31927b821af.

Check emitted SVG paths against literal composition, dependency and
realization expectations. Verify end shapes and label text and reject
wrong-end decoration paths whose metadata is unchanged. Keep emitted bytes
and all renderer, layout, schema, snapshots and other profiles unchanged.

Run the available native class profiler, ordinary and race tests, vet,
format, pack and exact-base committed memory checks. Keep the branch local
and verify its recovery bundle.
