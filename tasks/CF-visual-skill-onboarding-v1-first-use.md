---
id: CF-visual-skill-onboarding-v1
status: in-progress
owner: Kai Tait
repositories: [spik3r/clanker-foundry]
---

# Add a first-use path to standalone skill installation

## Implementation claim

Owner: Kai Tait. Update only `docs/standalone-skills.md` to add a concise
first-use flow for installing one selected skill into a fresh Codex or Claude
project, opening a new client session, and checking whether the skill is
discoverable. Keep the standalone path independent of Stow and personal
dotfiles. Preserve installer behavior and compatibility; do not change
installer code, the catalogue, QuickStart, or any skill instructions. Keep the
guide explicit about filesystem installation versus client discovery and report
any client-session checks that cannot be run. Validate the documented install
flow in disposable project roots and run the relevant repository validator.

Writable files are this task record, `docs/standalone-skills.md`, and new
immutable Project Memory source and event files under
`.project-memory/tasks/CF-visual-skill-onboarding-v1/`. No other paths are in
scope.
