# Execute the generated Quickstart validator

[Run the offline replay](run-offline.sh) against the unchanged project from
[Quickstart step 2](../../quickstart.md#2-generate-code-in-a-throwaway-project).
Run the replay from a checkout containing this guide. Separately keep the clean,
detached `FOUNDRY` checkout and its printed project path from the Quickstart.
The replay does not fetch that checkout or install a tool.

With Bash, Git, Python 3, Go **1.27.3** and Node **24** installed:

```bash
bash examples/quickstart-behaviour/run-offline.sh --foundry "$FOUNDRY" --project "$PROJECT"
```

Set `PROJECT` to the absolute project path printed by step 2. The runner
requires Foundry revision `d5f848b736fd616b016de79e057252bf92a2c348`, and
checks the copied initial inputs before building. Use only a trusted prepared
checkout with the complete pinned objects available locally. The runner
materializes the commit in disposable scratch from those Git objects and builds
there, never from the supplied working tree. It removes its temporary files on
exit and does not edit the supplied checkout or project. Git transports, Go
toolchain downloads and module downloads are disabled during replay;
provisioning the source and tools is separate.
If a required tool or pin is unavailable, the replay reports **NOT RUN** and
exits nonzero instead of claiming a partial acceptance pass.

The [runner's literal assertions](run-offline.sh) come from the requirement:
an article is allowed only when both editorial review and policy acknowledgement
are true. The unchanged old model and the deliberately wrong revised model both
generate and pass drift checking. Go expects exactly `both_true` and
`ack_missing` to fail on the old model, exactly `both_true` and `ack_false` on
the wrong variant, and all five cases to pass on the correct revision. An
unexpected test result or command exit is not an expected failure. The
TypeScript replay checks nine literal cases and expects
`old: 7/9`, `right: 9/9` and `wrong: 7/9`, including the exact failing case names.

This exercises ordinary decoded JSON values and proves the fictional
generation-to-execution path, not transport, application integration, human
review or approval.
