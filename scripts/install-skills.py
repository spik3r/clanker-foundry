#!/usr/bin/env python3
"""Install only selected Foundry skill-directory links; no general setup."""

import argparse
import os
from pathlib import Path
import re
import stat
import sys
from typing import NamedTuple


class Refusal(Exception):
    """A source or destination is not safe for this installation."""


class Link(NamedTuple):
    source: Path
    destination: Path
    present: bool


class Created(NamedTuple):
    path: Path
    identity: tuple
    symlink_target: Path | None


def inspect(path):
    try:
        return path.lstat()
    except FileNotFoundError:
        return None


def directory(path, *, required=False):
    info = inspect(path)
    if info is None and not required:
        return False
    if info is None or not stat.S_ISDIR(info.st_mode):
        raise Refusal(f"Expected a real directory: {path}")
    return True


def prepare(root, clients, names, source_root):
    """Check all selected paths before creating anything."""
    directory(root, required=True)
    root = root.resolve(strict=True)
    directory(source_root, required=True)
    source_root = source_root.resolve(strict=True)
    if root == source_root or source_root in root.parents:
        raise Refusal("Destination root must not be inside the Foundry skills directory")

    sources = []
    seen = set()
    for name in names:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise Refusal(f"Invalid skill name: {name!r}")
        if name in seen:
            raise Refusal(f"Duplicate skill: {name}")
        seen.add(name)
        source = source_root / name
        directory(source, required=True)
        entry = inspect(source / "SKILL.md")
        if entry is None or not stat.S_ISREG(entry.st_mode):
            raise Refusal(f"Expected a regular skill file: {source / 'SKILL.md'}")
        sources.append(source)

    missing_dirs = []
    links = []
    for client in clients:
        parent = root / client
        skills = parent / "skills"
        for path in (parent, skills):
            if not directory(path):
                missing_dirs.append(path)
        for source in sources:
            dest = skills / source.name
            info = inspect(dest)
            present = info is not None
            if present:
                try:
                    same = stat.S_ISLNK(info.st_mode) and dest.resolve(strict=True) == source
                except (OSError, RuntimeError):
                    same = False
                if not same:
                    raise Refusal(f"Conflict at {dest}; existing entry preserved")
            links.append(Link(source, dest, present))
    return missing_dirs, links


def identity(path):
    info = path.lstat()
    return info.st_dev, info.st_ino


def rollback(created):
    """Remove only entries created by this invocation and still owned by it."""
    for entry in reversed(created):
        try:
            if identity(entry.path) != entry.identity:
                raise Refusal(f"Entry changed: {entry.path}")
            if entry.symlink_target is None:
                entry.path.rmdir()  # Never remove a nonempty directory.
            else:
                if Path(os.readlink(entry.path)) != entry.symlink_target:
                    raise Refusal(f"Link changed: {entry.path}")
                entry.path.unlink()
        except (OSError, Refusal) as error:
            print(f"Rollback could not remove {entry.path}: {error}", file=sys.stderr)


def install(missing_dirs, links):
    created = []
    try:
        for path in missing_dirs:
            # mkdir and symlink have no overwrite mode. No concurrent writers
            # are supported; parent paths must stay stable during the operation.
            path.mkdir()
            created.append(Created(path, identity(path), None))
        for link in links:
            if not link.present:
                os.symlink(link.source, link.destination, target_is_directory=True)
                created.append(Created(link.destination, identity(link.destination), link.source))
    except (OSError, Refusal):
        rollback(created)
        raise


def root_path(value):
    # Path("") would silently target the working directory.
    if not value:
        raise argparse.ArgumentTypeError("expected a nonempty path (use . for the current directory)")
    return Path(value)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", choices=("user", "project"), required=True)
    parser.add_argument("--client", choices=("codex", "claude", "both"), required=True)
    parser.add_argument("--root", type=root_path, help="Existing project root or explicit user home root")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Show changes without writing (default)")
    mode.add_argument("--apply", action="store_true", help="Create missing links")
    mode.add_argument("--check", action="store_true", help="Require every selected link to be present")
    parser.add_argument("skills", nargs="+", metavar="SKILL", help="Exact skill directory name")
    args = parser.parse_args(argv)
    if args.scope == "project" and args.root is None:
        parser.error("--scope project requires --root")

    clients = {
        "codex": (".agents",),
        "claude": (".claude",),
        "both": (".agents", ".claude"),
    }[args.client]
    try:
        root = args.root.expanduser() if args.root is not None else Path.home()
        source_root = Path(__file__).resolve().parent.parent / "skills"
        missing_dirs, links = prepare(root, clients, args.skills, source_root)
        for link in links:
            label = "Present" if link.present else "Missing"
            print(f"{label}: {link.destination} -> {link.source}")
        if args.check:
            if any(not link.present for link in links):
                raise Refusal("Selected skill links are missing; run with --apply to create them")
            print("Selected skill links verified (client discovery not tested).")
        elif args.apply:
            sys.stdout.flush()
            install(missing_dirs, links)
            print("Selected skill links installed. Keep the Foundry checkout available.")
        else:
            print("Dry run; no files changed. Use --apply to create the missing links.")
    except (OSError, RuntimeError, Refusal) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
