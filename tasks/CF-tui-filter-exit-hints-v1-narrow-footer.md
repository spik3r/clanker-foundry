---
id: CF-tui-filter-exit-hints-v1
status: in-progress
owner: Foundry template maintenance contributor
repositories: [spik3r/clanker-foundry]
---

# Keep filter exit hints readable at the supported minimum width

## Implementation claim

Root coordinator reviewed and assigned this isolated slice after a synthetic
cloud PTY reproduction on main ea6aa1e. Existing overlapping PRs #109 and #121
are merged; the earlier navigation implementation event is complete and no active
PR was present. Scope: standalone filter-enabled record browser status footer,
generated acceptance, and matching compiler patch version/contract documentation.
Preserve full hints when they fit, the hosted shell model and full KeyHints API,
actual key bindings, input/selection state and upstream Flexgo pins. No deploy.
Show complete quit hints in both filtering and not-filtering states at 24x6, while
keeping the standard enter/esc/help affordances where possible.

Paths: modeling/tui/templates/view.go.tmpl, modeling/tui/acceptance/filter_test.go.txt,
modeling/tui/generated_test.go, modeling/tui/contract.go,
modeling/tui/contract_test.go, modeling/tui/hosted_test.go, modeling/tui/options_test.go,
modeling/tui/PROFILE.md, modeling/tui/README.md, plus this record and new
immutable Project Memory evidence. No schema, state, layout or app source changes.

Reproduce a failure from an unchanged generator with a synthetic model adding
only a filter to the baseline. Verify generated behavior at 24x6 and 60x6 in
the real demo and generated package with independent expectations. Run generated
filter suites for standalone and hosted, surrounding TUI tests, repository
validation and exact committed lifecycle coverage before handoff.
