# Install selected Foundry skills

Use this route if you want just a few skills, not GNU Stow, global
instructions, a project baseline or the rest of the Foundry pack.
It requires Python 3.10 or later and filesystem support for directory symlinks.
The documented client paths are for Linux and macOS; the regression runs on
Linux, not Windows or a running client.

Get a reviewed Foundry checkout and keep it in a stable location. For example:

```sh
git clone https://github.com/spik3r/clanker-foundry.git "$HOME/clanker-foundry"
foundry="$HOME/clanker-foundry"
ls "$foundry/skills"
```

Each skill is its own directory with `SKILL.md` and a usage `README.md`.
Pick the directory names you want; the installer does not maintain a second
list. Review the checkout revision and skill instructions before installing.

## For your user account

Install only the named skills for Codex. The first command previews the exact
paths; the second creates the links. For Claude Code use `--client claude`,
or use `--client both` to install the selection for both.

```sh
python3 "$foundry/scripts/install-skills.py" --scope user --client codex diagram-authoring documentation-pipeline
python3 "$foundry/scripts/install-skills.py" --scope user --client codex --apply diagram-authoring documentation-pipeline
python3 "$foundry/scripts/install-skills.py" --scope user --client codex --check diagram-authoring documentation-pipeline
```

User scope targets the home directory. The links go into
`~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code.
Use `--root PATH` to explicitly choose a different existing home root
(for example, to test an installation in an isolated directory).

## For one project

Select an existing project root explicitly; no Git submodule or project
instruction files are required. Use the dry run and check in the same way as
for user scope.

```sh
python3 "$foundry/scripts/install-skills.py" --scope project --root "/path/to/my project" --client both --apply diagram-authoring
```

This creates `.agents/skills/diagram-authoring` and
`.claude/skills/diagram-authoring` beneath that project, not in your home.

## Check first use in a fresh project

Start with a new empty project directory. Preview the selected skill, apply the
link, and check it from that same project root:

```sh
project="$(mktemp -d)"
python3 "$foundry/scripts/install-skills.py" --scope project --root "$project" --client both diagram-authoring
python3 "$foundry/scripts/install-skills.py" --scope project --root "$project" --client both --apply diagram-authoring
python3 "$foundry/scripts/install-skills.py" --scope project --root "$project" --client both --check diagram-authoring
ls -l "$project/.agents/skills/diagram-authoring" "$project/.claude/skills/diagram-authoring"
```

Then open a new Codex or Claude session with that project as its working
directory. Ask the client to use `diagram-authoring` for a small flowchart of a
library member borrowing and returning a book, or use the client’s normal
skill-selection command. Confirm the response follows that skill’s instructions. An already-running session may not
rescan project skills; start a new session after installation. If the skill is
not available, confirm the session opened the same project root and that the
links point to the reviewed Foundry checkout. The installer checks filesystem
links; client discovery depends on the client and session.

## What is installed

- The links point at whole skill directories in the same Foundry checkout.
  Instructions can resolve `SKILL.md` to its real path to find Foundry's
  models, templates and other linked resources. No separate copies drift.
- Keep the checkout at that location. Moving or deleting it breaks the links;
  changing its revision changes the skills. Review updates before switching
  revisions. Remove unwanted links explicitly after verifying their targets.
- Only the named links and their missing parent directories are created.
  Existing matching links are accepted; conflicts, dangling links and
  symlinked client directories are refused, including when only dry-running.
  Other skills and agent instruction files stay unchanged.
- An ordinary creation error removes the links and empty directories created
  by that invocation when they still match. Keep the source and destination
  directory layout stable and do not run concurrent installers or edit paths
  during installation. A killed process or failed cleanup can leave entries;
  inspect the reported paths before retrying. This is not a transaction.
- The installer only verifies filesystem links. Restart or open a new client
  session and inspect the available skills if a running session has not
  discovered them. Invoke the selected skill using the client's normal
  mechanism. Client loading, toolchains and any later generation dependencies
  are not installed or tested by this command.

For the full pack and its machine-wide instruction wiring, see the
[existing setup guide](getting-started.md) instead.
