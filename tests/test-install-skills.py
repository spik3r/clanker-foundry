"""Actual CLI and deterministic ordinary-error regression in disposable roots."""

import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts/install-skills.py"
SKILLS = REPO / "skills"
SELECTION = "diagram-authoring"
OTHER = "adr"


def load_installer():
    spec = importlib.util.spec_from_file_location("standalone_skills", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="skill installer ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.home = self.root / "my home"
        self.project = self.root / "my project"
        self.home.mkdir()
        self.project.mkdir()

    def run_cli(self, *args, ok=True, script=SCRIPT):
        env = dict(os.environ, HOME=str(self.home), PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run(
            [sys.executable, "-B", str(script), *args],
            cwd=self.project, env=env, capture_output=True, text=True, timeout=10,
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result.stdout + result.stderr

    def assert_installed(self, root, client, name):
        link = root / client / "skills" / name
        self.assertTrue(link.is_symlink(), link)
        self.assertEqual(link.resolve(strict=True), SKILLS / name)
        self.assertEqual((link / "SKILL.md").resolve(strict=True), SKILLS / name / "SKILL.md")
        self.assertEqual((link / "SKILL.md").read_bytes(), (SKILLS / name / "SKILL.md").read_bytes())
        return link

    def test_dry_run_and_check_are_read_only(self):
        args = ("--scope", "user", "--client", "both", SELECTION)
        output = self.run_cli(*args)
        self.assertIn(str(self.home / ".agents/skills" / SELECTION), output)
        self.assertIn(str(self.home / ".claude/skills" / SELECTION), output)
        self.assertIn("Dry run", output)
        self.run_cli("--dry-run", *args)
        self.run_cli("--check", *args, ok=False)
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_empty_root_cannot_select_working_directory(self):
        for scope in ("project", "user"):
            for mode in ((), ("--dry-run",), ("--apply",)):
                with self.subTest(scope=scope, mode=mode):
                    output = self.run_cli("--scope", scope, "--root", "", "--client", "both",
                                          *mode, SELECTION, ok=False)
                    self.assertIn("--root", output)
                    self.assertEqual(list(self.project.iterdir()), [])
                    self.assertEqual(list(self.home.iterdir()), [])

        # Even when both links exist here, check must require an intentional root.
        args = ("--scope", "project", "--client", "both", SELECTION)
        self.run_cli("--apply", "--root", ".", *args)
        self.run_cli("--check", "--root", ".", *args)
        for scope in ("project", "user"):
            self.run_cli("--check", "--scope", scope, "--root=", "--client", "both", SELECTION, ok=False)

    def test_user_install_is_selected_only_and_idempotent(self):
        args = ("--scope", "user", "--client", "codex", SELECTION, OTHER)
        preserved_dir = self.home / ".agents/skills"
        preserved_dir.mkdir(parents=True)
        unrelated = preserved_dir / "local-skill"
        unrelated.mkdir()
        local = unrelated / "SKILL.md"
        local.write_text("local instruction\n")
        global_file = self.home / ".agents/AGENTS.md"
        global_file.write_bytes(b"keep existing instructions\n")
        self.run_cli("--apply", *args)
        chosen = self.assert_installed(self.home, ".agents", SELECTION)
        self.assert_installed(self.home, ".agents", OTHER)
        inode = chosen.lstat().st_ino
        self.run_cli("--apply", *args)
        self.run_cli("--check", *args)
        self.assertEqual(chosen.lstat().st_ino, inode)
        self.assertEqual(set(p.name for p in preserved_dir.iterdir()), {SELECTION, OTHER, "local-skill"})
        self.assertEqual(local.read_text(), "local instruction\n")
        self.assertEqual(global_file.read_bytes(), b"keep existing instructions\n")
        self.assertFalse((self.home / ".claude").exists())

    def test_project_both_clients_and_real_path_references(self):
        # A consumer with no baseline or shared instructions, independent of
        # the Foundry worktree. Resolve the actual SKILL.md before its links.
        args = ("--scope", "project", "--root", str(self.project), "--client", "both", SELECTION)
        self.run_cli("--apply", *args)
        self.run_cli("--check", *args)
        for client in (".agents", ".claude"):
            link = self.assert_installed(self.project, client, SELECTION)
            real_skill = (link / "SKILL.md").resolve(strict=True)
            guide = (real_skill.parent / "../../templates/diagrams/README.md").resolve(strict=True)
            self.assertEqual(guide, REPO / "templates/diagrams/README.md")
            self.assertEqual((guide.parent / "flowchart-swimlane.json").read_bytes(),
                             (REPO / "templates/diagrams/flowchart-swimlane.json").read_bytes())
            self.assertEqual(list((link.parent).iterdir()), [link])
        self.assertEqual(set(p.name for p in self.project.iterdir()), {".agents", ".claude"})
        self.assertEqual(list(self.home.iterdir()), [])

    def test_explicit_user_root_and_claude_only(self):
        args = ("--scope", "user", "--root", str(self.project), "--client", "claude", OTHER)
        self.run_cli("--apply", *args)
        self.assert_installed(self.project, ".claude", OTHER)
        self.run_cli("--check", *args)
        self.assertFalse((self.project / ".agents").exists())
        self.assertEqual(list(self.home.iterdir()), [])

    def test_existing_relative_link_to_same_source_is_accepted(self):
        dest = self.project / ".agents/skills" / SELECTION
        dest.parent.mkdir(parents=True)
        old_target = os.path.relpath(SKILLS / SELECTION, dest.parent)
        dest.symlink_to(old_target, target_is_directory=True)
        args = ("--scope", "project", "--root", str(self.project), "--client", "codex", SELECTION)
        self.run_cli("--check", *args)
        self.run_cli("--apply", *args)
        self.assertEqual(os.readlink(dest), old_target)

    def test_conflict_in_later_client_stops_all_changes(self):
        dest = self.home / ".claude/skills" / OTHER
        dest.parent.mkdir(parents=True)
        dest.write_bytes(b"user owned\n")
        args = ("--scope", "user", "--client", "both", SELECTION, OTHER)
        self.run_cli(*args, ok=False)
        self.run_cli("--apply", *args, ok=False)
        self.assertFalse((self.home / ".agents").exists())
        self.assertFalse((dest.parent / SELECTION).exists())
        self.assertEqual(dest.read_bytes(), b"user owned\n")

    def test_directories_wrong_links_and_dangling_links_are_preserved(self):
        dest = self.home / ".agents/skills" / SELECTION
        dest.parent.mkdir(parents=True)
        args = ("--scope", "user", "--client", "codex", SELECTION)
        dest.mkdir()
        sentinel = dest / "SKILL.md"
        sentinel.write_bytes(b"unrelated\n")
        self.run_cli("--apply", *args, ok=False)
        self.assertEqual(sentinel.read_bytes(), b"unrelated\n")
        shutil.rmtree(dest)  # Only this disposable test fixture.
        dest.symlink_to(SKILLS / OTHER, target_is_directory=True)
        self.run_cli("--apply", *args, ok=False)
        self.assertEqual(dest.resolve(), SKILLS / OTHER)
        dest.unlink()
        target = self.root / "missing-target"
        dest.symlink_to(target, target_is_directory=True)
        self.run_cli("--apply", *args, ok=False)
        self.assertTrue(dest.is_symlink())
        self.assertEqual(os.readlink(dest), str(target))

    def test_symlinked_client_or_skills_parent_is_refused(self):
        outside = self.root / "other directory"
        outside.mkdir()
        agent = self.home / ".agents"
        args = ("--scope", "user", "--client", "codex", SELECTION)
        agent.symlink_to(outside, target_is_directory=True)
        self.run_cli("--apply", *args, ok=False)
        self.assertTrue(agent.is_symlink())
        self.assertEqual(list(outside.iterdir()), [])
        agent.unlink()
        agent.mkdir()
        (agent / "skills").symlink_to(outside, target_is_directory=True)
        self.run_cli("--apply", *args, ok=False)
        self.assertTrue((agent / "skills").is_symlink())
        self.assertEqual(list(outside.iterdir()), [])

    def test_nondirectory_parent_and_invalid_root_refused(self):
        (self.home / ".agents").write_text("not a directory")
        self.run_cli("--apply", "--scope", "user", "--client", "codex", SELECTION, ok=False)
        self.assertEqual((self.home / ".agents").read_text(), "not a directory")
        missing = self.root / "missing root"
        self.run_cli("--apply", "--scope", "project", "--root", str(missing),
                     "--client", "codex", SELECTION, ok=False)
        self.assertFalse(missing.exists())
        alias = self.root / "project alias"
        alias.symlink_to(self.project, target_is_directory=True)
        self.run_cli("--apply", "--scope", "project", "--root", str(alias),
                     "--client", "codex", SELECTION, ok=False)
        self.assertEqual(list(self.project.iterdir()), [])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO creation unavailable")
    def test_special_file_parent_is_refused(self):
        parent = self.home / ".agents"
        os.mkfifo(parent)
        self.run_cli("--apply", "--scope", "user", "--client", "codex", SELECTION, ok=False)
        self.assertTrue(parent.is_fifo())

    def test_invalid_names_selection_and_scope_refused_before_writes(self):
        args = ("--scope", "user", "--client", "both", "--apply")
        for bad in ("../diagram-authoring", "nonexistent-skill", "", "ADR", SELECTION + "/"):
            with self.subTest(bad=bad):
                self.run_cli(*args, SELECTION, bad, ok=False)
        self.run_cli(*args, SELECTION, SELECTION, ok=False)
        self.run_cli(*args, ok=False)
        self.run_cli("--scope", "project", "--client", "codex", "--apply", SELECTION, ok=False)
        self.run_cli("--scope", "user", "--apply", SELECTION, ok=False)
        self.run_cli("--scope", "user", "--client", "codex", "--apply", "--check", SELECTION, ok=False)
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_source_checkout_path_with_spaces_and_bad_skill_files(self):
        # A minimal disposable source checkout exercises literal paths; no
        # real Foundry files are changed.
        source = self.root / "foundry checkout"
        (source / "scripts").mkdir(parents=True)
        script = source / "scripts/install-skills.py"
        shutil.copyfile(SCRIPT, script)
        good = source / "skills/example"
        good.mkdir(parents=True)
        (good / "SKILL.md").write_text("example")
        bad = source / "skills/bad-skill"
        bad.mkdir()
        outside = self.root / "outside.txt"
        outside.write_text("not a skill")
        (bad / "SKILL.md").symlink_to(outside)
        args = ("--scope", "user", "--client", "codex", "--apply")
        self.run_cli(*args, "example", "bad-skill", ok=False, script=script)
        (source / "skills/alias-skill").symlink_to(good, target_is_directory=True)
        self.run_cli(*args, "alias-skill", ok=False, script=script)
        self.run_cli("--scope", "project", "--root", str(good), "--client", "codex",
                     "--apply", "example", ok=False, script=script)
        self.assertEqual(list(good.iterdir()), [good / "SKILL.md"])
        self.assertEqual(list(self.home.iterdir()), [])
        self.run_cli(*args, "example", script=script)
        dest = self.home / ".agents/skills/example"
        self.assertEqual(dest.resolve(strict=True), good)
        self.assertEqual((dest / "SKILL.md").read_text(), "example")
        self.run_cli("--scope", "user", "--client", "codex", "--check", "example", script=script)

    def test_ordinary_mid_apply_failure_rolls_back_only_created_entries(self):
        installer = load_installer()
        agent = self.home / ".agents/skills"
        agent.mkdir(parents=True)
        existing = agent / SELECTION
        existing.symlink_to(SKILLS / SELECTION, target_is_directory=True)
        unrelated = agent / "local"
        unrelated.write_text("keep")
        old_inode = existing.lstat().st_ino
        missing, links = installer.prepare(self.home, (".agents", ".claude"),
                                           (SELECTION, OTHER), SKILLS)
        real_symlink = os.symlink
        made = []

        def fail_second(source, destination, **kwargs):
            if made:
                raise OSError("injected ordinary symlink creation failure")
            real_symlink(source, destination, **kwargs)
            made.append(destination)

        # The first new symlink and client directories are really created;
        # inject one ordinary syscall failure on the second creation.
        with patch.object(installer.os, "symlink", side_effect=fail_second):
            with self.assertRaisesRegex(OSError, "injected ordinary"):
                installer.install(missing, links)
        self.assertEqual(len(made), 1)
        self.assertFalse(made[0].is_symlink())
        self.assertFalse((self.home / ".claude").exists())
        self.assertEqual(existing.lstat().st_ino, old_inode)
        self.assertEqual(unrelated.read_text(), "keep")
        self.assertEqual(set(agent.iterdir()), {existing, unrelated})


if __name__ == "__main__":
    unittest.main(verbosity=2)
