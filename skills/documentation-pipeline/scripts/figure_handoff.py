#!/usr/bin/env python3
"""Prepare or independently check a local, single-diagram report handoff."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import zlib

sys.dont_write_bytecode = True
import docgen

RECEIPT_VERSION = "foundry-figure-handoff/v1"
RECIPE = ["--export-type=png", "--export-area-page", "--export-dpi=192"]
NATIVE_FILES = {"diagram.svg", "model.json", "foundry-manifest.json"}
PROFILES = {
    "process-diagram/v1", "flowchart/v1", "architecture-diagram/v1",
    "class-diagram/v1", "sequence-diagram/v1",
}
MAX_BYTES = 64 * 1024 * 1024
HASH = re.compile(r"[0-9a-f]{64}")


class HandoffError(ValueError):
    """A refused handoff or a difference from fresh regeneration."""


def digest(data):
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def file_bytes(path, label):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
        raise HandoffError(f"{label}: expected a regular file within 64 MiB")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HandoffError(f"{label}: exceeds 64 MiB")
    return data


def directory(path, label):
    if not stat.S_ISDIR(path.lstat().st_mode):
        raise HandoffError(f"{label}: expected a real directory")
    return path.resolve(strict=True)


def json_bytes(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=docgen.unique_keys)


def json_file(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def figure_block(report):
    # Walk the existing model to locate exactly one figure. Full schema/media
    # validation runs via docgen after the new PNG exists in private staging.
    docgen.fields(report, "model", ("profileVersion", "audience", "readerTasks", "pages"), ("language",))
    if report["profileVersion"] != "documentation/v1":
        raise HandoffError("report: expected documentation/v1")
    figures = []
    for i, page in enumerate(docgen.array(report["pages"], "pages")):
        docgen.fields(page, f"pages[{i}]", ("id", "title", "summary", "sections"), ("parent",))
        for j, section in enumerate(docgen.array(page["sections"], "sections")):
            docgen.fields(section, "section", ("heading", "blocks"))
            for k, block in enumerate(docgen.array(section["blocks"], "blocks")):
                if not isinstance(block, dict):
                    raise HandoffError("report: expected a block object")
                if block.get("type") == "figure":
                    figures.append((f"pages[{i}].sections[{j}].blocks[{k}]", block))
    if len(figures) != 1:
        raise HandoffError("report: expected exactly one diagram figure")
    location, block = figures[0]
    docgen.fields(block, location, ("type", "kind", "path", "alt", "caption"))
    for field in ("kind", "path", "alt", "caption"):
        docgen.string(block[field], f"{location}.{field}")
    if block["kind"] != "diagram" or not block["path"].endswith(".png") or not docgen.IMAGE_PATH.fullmatch(block["path"]):
        raise HandoffError("figure: expected a relative lowercase diagram PNG path")
    return {"location": location, **block}


def executable(path, expected, label):
    if not HASH.fullmatch(expected):
        raise HandoffError(f"{label}: expected a lowercase SHA-256")
    # Installed executables may be symlinks to regular versioned binaries;
    # use the resolved binary, and verify its bytes before any execution.
    path = path.resolve(strict=True)
    data = file_bytes(path, label)
    if digest(data)["sha256"] != expected or not os.access(path, os.X_OK):
        raise HandoffError(f"{label}: executable identity mismatch")
    return path


def run(command, cwd, label):
    result = subprocess.run(
        [str(arg) for arg in command], cwd=cwd, capture_output=True,
        text=True, check=False, timeout=120,
    )
    if result.returncode:
        raise HandoffError(f"{label}: command failed (exit {result.returncode})")
    return result.stdout


def checked_native(args, stage, tools):
    source = file_bytes(args.source, "source model")
    source_path = stage / "source.json"
    source_path.write_bytes(source)
    original = directory(args.native, "native bundle")
    names = {entry.name for entry in original.iterdir()}
    if names not in (NATIVE_FILES, NATIVE_FILES | {"diagram.bpmn"}):
        raise HandoffError("native bundle: expected an intact generated diagram bundle")
    native = stage / "native"
    native.mkdir()
    for name in sorted(names):
        (native / name).write_bytes(file_bytes(original / name, f"native {name}"))
    generator = tools["diagramgen"]
    validation = run([generator, "validate", source_path], stage, "diagramgen validate")
    checked = run([generator, "check", source_path, native], stage, "diagramgen check")
    identity = json_bytes(checked.encode("utf-8"))
    docgen.fields(identity, "native identity", ("contract", "profile", "sourceSHA256", "canonicalSHA256"))
    if (validation != checked or identity["contract"] != "foundry-generator/v1"
            or not isinstance(identity["profile"], str) or identity["profile"] not in PROFILES
            or identity["sourceSHA256"] != digest(source)["sha256"]
            or not isinstance(identity["canonicalSHA256"], str) or not HASH.fullmatch(identity["canonicalSHA256"])):
        raise HandoffError("native identity: unexpected checker result")
    manifest_raw = (native / "foundry-manifest.json").read_bytes()
    manifest = json_bytes(manifest_raw)
    docgen.fields(manifest, "native manifest", ("manifestVersion", "profile", "generator", "model", "files"))
    docgen.fields(manifest["generator"], "native generator", ("id", "version", "toolchain"))
    for key in ("id", "version", "toolchain"):
        docgen.string(manifest["generator"][key], f"native generator.{key}")
    docgen.fields(manifest["model"], "native manifest model", ("canonicalSHA256",))
    if (manifest["manifestVersion"] != "foundry-generator-manifest/v1"
            or manifest["generator"]["id"] != "diagramgen"
            or manifest["profile"] != identity["profile"]
            or manifest["model"]["canonicalSHA256"] != identity["canonicalSHA256"]):
        raise HandoffError("native manifest: identity mismatch")
    listed = {}
    for record in docgen.array(manifest["files"], "native manifest files"):
        docgen.fields(record, "native manifest file", ("path", "sha256", "bytes"))
        name = record["path"]
        if not isinstance(name, str) or name not in names - {"foundry-manifest.json"} or name in listed:
            raise HandoffError("native manifest: invalid or duplicate file path")
        listed[name] = {"sha256": record["sha256"], "bytes": record["bytes"]}
    expected = {name: digest((native / name).read_bytes()) for name in names - {"foundry-manifest.json"}}
    if any(type(item["bytes"]) is not int for item in listed.values()) or listed != expected:
        raise HandoffError("native manifest: file digest or inventory mismatch")
    return native / "diagram.svg", {
        "source": digest(source), "canonicalSHA256": identity["canonicalSHA256"],
        "profile": identity["profile"], "manifest": digest(manifest_raw),
        "svg": expected["diagram.svg"], "generator": manifest["generator"],
        "diagramgenSHA256": args.diagramgen_sha256,
    }


def png_info(data):
    # The held converter produces PNG. Inspect framing, CRC and physical
    # resolution rather than trusting a filename or magic alone.
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise HandoffError("converted image: expected PNG")
    pos, dims, ppm, idat = 8, None, None, False
    while pos + 12 <= len(data):
        size, tag = struct.unpack_from(">I4s", data, pos)
        end = pos + 12 + size
        if end > len(data):
            break
        payload = data[pos + 8:end - 4]
        if zlib.crc32(tag + payload) != struct.unpack_from(">I", data, end - 4)[0]:
            break
        if pos == 8 and tag != b"IHDR":
            break
        if tag == b"IHDR":
            if pos != 8 or size != 13:
                break
            dims = struct.unpack_from(">II", payload)
        elif tag == b"pHYs":
            if ppm is not None or size != 9:
                break
            ppm = struct.unpack(">IIB", payload)
        elif tag == b"IDAT":
            idat = idat or bool(size)
        elif tag == b"IEND":
            # 192 DPI rounded to nearest whole pixel/metre.
            if (size == 0 and end == len(data) and dims and all(dims)
                    and ppm == (7559, 7559, 1) and idat):
                return {"pixels": list(dims), "pixelsPerMetre": list(ppm[:2]), "recipeDPI": 192}
            break
        pos = end
    raise HandoffError("converted image: incomplete PNG or wrong 192 DPI metadata")


def inventory(root):
    """List real files/directories before reading any supplied file contents."""
    result = {}
    def fail(error):
        raise error
    for current, dirs, files in os.walk(root, followlinks=False, onerror=fail):
        for name in dirs:
            entry = Path(current) / name
            directory(entry, "handoff directory")
            result[entry.relative_to(root).as_posix()] = "directory"
        for name in files:
            entry = Path(current) / name
            if not stat.S_ISREG(entry.lstat().st_mode):
                raise HandoffError("handoff: expected regular files")
            result[entry.relative_to(root).as_posix()] = "file"
    return result


def derive(args, stage, bundle):
    report = file_bytes(args.report, "report model")
    figure = figure_block(json_bytes(report))
    # Check the held executables before any native rendering.
    tools = {
        "diagramgen": executable(args.diagramgen, args.diagramgen_sha256, "diagramgen"),
        "inkscape": executable(args.inkscape, args.inkscape_sha256, "Inkscape"),
    }
    version = run([tools["inkscape"], "--version"], stage, "Inkscape version").strip()
    if not version.startswith("Inkscape ") or version != args.inkscape_version:
        raise HandoffError("Inkscape: version mismatch")
    svg, native = checked_native(args, stage, tools)
    bundle.mkdir()
    target = bundle / figure["path"]
    target.parent.mkdir(parents=True, exist_ok=True)
    run([tools["inkscape"], svg, *RECIPE, f"--export-filename={target}"], stage, "Inkscape export")
    png = file_bytes(target, "converted PNG")
    report_path = bundle / "report.json"
    report_path.write_bytes(report)
    docgen.load_model(report_path)
    receipt = {
        "receiptVersion": RECEIPT_VERSION,
        "native": native,
        "report": digest(report),
        "figure": figure,
        "conversion": {"recipe": RECIPE, "version": version, "inkscapeSHA256": args.inkscape_sha256},
        "png": {**digest(png), **png_info(png), "path": figure["path"]},
    }
    (bundle / "receipt.json").write_bytes(json_file(receipt))
    return receipt


def target_path(args):
    destination = args.target.absolute()
    parent = directory(destination.parent, "output parent")
    target = parent / destination.name
    # Inputs and destination must remain stable with no concurrent writers.
    # Check canonical containment; no writes into native/input locations.
    paths = [args.source.resolve(strict=True), args.report.resolve(strict=True),
             args.native.resolve(strict=True), args.diagramgen.resolve(strict=True),
             args.inkscape.resolve(strict=True)]
    for path in paths:
        if path == target or path.is_relative_to(target) or target.is_relative_to(path):
            raise HandoffError("handoff: overlaps an input")
    return target


def prepare(args):
    target = target_path(args)
    if target.exists() or target.is_symlink():
        raise HandoffError("handoff: output already exists")
    with TemporaryDirectory(prefix=".figure-handoff-", dir=target.parent) as temporary:
        stage = Path(temporary)
        bundle = stage / "handoff"
        derive(args, stage, bundle)
        if target.exists() or target.is_symlink():
            raise HandoffError("handoff: output already exists")
        bundle.rename(target)


def check(args):
    target = directory(target_path(args), "handoff")
    with TemporaryDirectory(prefix=".figure-check-") as temporary:
        stage = Path(temporary)
        fresh = stage / "handoff"
        derive(args, stage, fresh)
        # Compare complete regenerated receipt bytes (strict version, schema,
        # and values) and actual PNG/report bytes, not a supplied digest alone.
        observed, expected = inventory(target), inventory(fresh)
        if observed != expected:
            raise HandoffError("handoff drift: file or directory inventory differs")
        for name, kind in sorted(expected.items()):
            if kind == "file" and file_bytes(target / name, "handoff file") != file_bytes(fresh / name, "fresh file"):
                raise HandoffError(f"handoff drift: {name} differs from fresh regeneration")
        docgen.load_model(target / "report.json")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("prepare", "check"):
        sub = commands.add_parser(command)
        for name in ("source", "native", "report", "diagramgen", "inkscape"):
            sub.add_argument(f"--{name}", type=Path, required=True)
        for name in ("diagramgen-sha256", "inkscape-sha256", "inkscape-version"):
            sub.add_argument(f"--{name}", required=True)
        sub.add_argument("--out" if command == "prepare" else "--handoff", dest="target", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        (prepare if args.command == "prepare" else check)(args)
    except (OSError, ValueError, subprocess.SubprocessError, UnicodeError) as error:
        print(f"figure_handoff: {error}", file=sys.stderr)
        return 2
    print(f"{'Prepared' if args.command == 'prepare' else 'Checked'} {args.target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
