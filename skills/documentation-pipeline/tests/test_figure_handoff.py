import argparse
import copy
import json
from pathlib import Path
import shutil
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

SKILL = Path(__file__).resolve().parents[1]
FOUNDRY = SKILL.parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import docgen
import figure_handoff as handoff


def png(rgb):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"pHYs", struct.pack(">IIB", 7559, 7559, 1))
            + chunk(b"IDAT", zlib.compress(b"\x00" + rgb)) + chunk(b"IEND", b""))


class FigureHandoffTests(unittest.TestCase):
    """Exercise local logic and staged filesystem seams, not native rendering."""

    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        # The product resolves paths; the temporary directory may be reached
        # through a symlink, such as /var on macOS.
        self.root = Path(temporary.name).resolve()
        self.source = self.root / "order.json"
        shutil.copyfile(FOUNDRY / "modeling/diagram/examples/order.json", self.source)
        self.native = self.root / "native"
        shutil.copytree(FOUNDRY / "modeling/diagram/examples/generated/order", self.native)
        self.native_snapshot = self.snapshot(self.native)
        self.source_raw = self.source.read_bytes()
        self.model = {
            "profileVersion": "documentation/v1", "audience": "Coordinator", "readerTasks": ["Choose the branch"],
            "pages": [{"id": "order", "title": "Order handling", "summary": "Check stock.",
                       "sections": [{"heading": "Next steps", "blocks": [
                           {"type": "figure", "kind": "diagram", "path": "figures/order.png",
                            "alt": "The stock decision", "caption": "Ship if yes; notify if no."},
                           {"type": "table", "columns": ["From", "Condition", "To"],
                            "rows": [["In stock?", "yes", "Ship order"], ["In stock?", "no", "Notify customer"]]},
                       ]}]}],
        }
        self.report = self.root / "original-report.json"
        self.write_report()
        self.png = png(b"\x00\x12\x34")
        self.other_png = png(b"\xff\xed\xcb")
        self.bin = {}
        for name in ("diagramgen", "inkscape"):
            path = self.root / name
            path.write_bytes(f"held executable {name}".encode())
            path.chmod(0o700)
            self.bin[name] = path
        self.target = self.root / "handoff"
        self.args = argparse.Namespace(
            source=self.source, native=self.native, report=self.report,
            diagramgen=self.bin["diagramgen"], diagramgen_sha256=handoff.digest(self.bin["diagramgen"].read_bytes())["sha256"],
            inkscape=self.bin["inkscape"], inkscape_sha256=handoff.digest(self.bin["inkscape"].read_bytes())["sha256"],
            inkscape_version="Inkscape 1.4 test seam", target=self.target,
        )
        self.calls = []
        self.fail_export = False
        self.fail_validate = False
        self.mock = patch.object(handoff, "run", side_effect=self.native_command)
        self.mock.start()
        self.addCleanup(self.mock.stop)

    @staticmethod
    def snapshot(root):
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    @property
    def block(self):
        return self.model["pages"][0]["sections"][0]["blocks"][0]

    def write_report(self):
        self.report.write_bytes(json.dumps(self.model, indent=2).encode() + b"\n")

    def native_command(self, command, cwd, label):
        # This fixture deliberately isolates native subprocesses. It proves
        # argument and byte handoff behavior, not the layout or renderer.
        self.calls.append(label)
        if command[0] == self.bin["diagramgen"]:
            self.assertIn(command[1], ("validate", "check"))
            self.assertNotEqual(command[2], self.source)
            if self.fail_validate or command[2].read_bytes() != self.source_raw:
                raise handoff.HandoffError("diagramgen check: rejected source")
            if command[1] == "check":
                self.assertNotEqual(command[3], self.native)
                self.assertEqual(self.snapshot(command[3]), self.native_snapshot)
            manifest = json.loads(self.native_snapshot["foundry-manifest.json"])
            return json.dumps({"contract": "foundry-generator/v1", "profile": manifest["profile"],
                               "sourceSHA256": handoff.digest(self.source_raw)["sha256"],
                               "canonicalSHA256": manifest["model"]["canonicalSHA256"]}) + "\n"
        self.assertEqual(command[0], self.bin["inkscape"])
        if command[1] == "--version":
            self.assertEqual(len(command), 2)
            return "Inkscape 1.4 test seam\n"
        self.assertEqual(command[1].read_bytes(), self.native_snapshot["diagram.svg"])
        self.assertEqual(command[2:-1], handoff.RECIPE)
        self.assertTrue(command[-1].startswith("--export-filename="))
        target = Path(command[-1].split("=", 1)[1])
        self.assertNotEqual(target, self.target / self.block["path"])
        target.write_bytes(self.png)
        if self.fail_export:
            raise handoff.HandoffError("converter failed after writing")
        return ""

    def assert_refused(self, pattern, prepare=True):
        with self.assertRaisesRegex((ValueError, OSError), pattern):
            (handoff.prepare if prepare else handoff.check)(self.args)
        self.assertFalse(any(self.root.glob(".figure-handoff-*")))

    def test_prepare_check_preserve_exact_model_and_native_inputs(self):
        handoff.prepare(self.args)
        self.assertEqual((self.target / "report.json").read_bytes(), self.report.read_bytes())
        self.assertEqual((self.target / "figures/order.png").read_bytes(), self.png)
        receipt = json.loads((self.target / "receipt.json").read_bytes())
        self.assertEqual(receipt["receiptVersion"], "foundry-figure-handoff/v1")
        self.assertEqual(receipt["figure"], {"location": "pages[0].sections[0].blocks[0]", **self.block})
        self.assertEqual(receipt["png"]["pixels"], [1, 1])
        self.assertEqual(receipt["png"]["recipeDPI"], 192)
        self.assertEqual(receipt["native"]["svg"], handoff.digest(self.native_snapshot["diagram.svg"]))
        before = self.snapshot(self.target)
        handoff.check(self.args)
        self.assertEqual(self.snapshot(self.target), before)
        self.assertEqual(self.snapshot(self.native), self.native_snapshot)
        self.assertEqual(self.source.read_bytes(), self.source_raw)
        self.assertEqual(self.calls.count("Inkscape export"), 2)
        self.assertEqual(self.calls.count("diagramgen check"), 2)
        docgen.load_model(self.target / "report.json")

    def test_stale_png_with_forged_digest_fails_fresh_conversion(self):
        handoff.prepare(self.args)
        (self.target / "figures/order.png").write_bytes(self.other_png)
        receipt_path = self.target / "receipt.json"
        receipt = json.loads(receipt_path.read_bytes())
        receipt["png"].update(handoff.digest(self.other_png))
        receipt_path.write_bytes(handoff.json_file(receipt))
        docgen.load_model(self.target / "report.json")  # ordinary docgen accepts the stale image
        before = self.snapshot(self.target)
        self.assert_refused("differs from fresh regeneration", prepare=False)
        self.assertEqual(self.snapshot(self.target), before)
        self.assertEqual(self.calls.count("Inkscape export"), 2)

    def test_changed_report_figure_refuses_including_alt_caption_path(self):
        handoff.prepare(self.args)
        original = copy.deepcopy(self.model)
        for key, value in (("alt", "A changed alt"), ("caption", "A changed caption"), ("path", "figures/else.png")):
            with self.subTest(key=key):
                self.model = copy.deepcopy(original)
                self.block[key] = value
                self.write_report()
                self.assert_refused("handoff drift", prepare=False)

    def test_bad_figure_shape_and_paths_rejected_before_tools(self):
        original = copy.deepcopy(self.model)
        for key, value in (("path", "../outside.png"), ("path", "/absolute.png"), ("path", "figure.jpg"),
                           ("path", "Figure.png"), ("kind", "chart"), ("alt", ""), ("caption", ""), ("extra", True)):
            with self.subTest(key=key, value=value):
                self.model = copy.deepcopy(original)
                self.block[key] = value
                self.write_report()
                self.assert_refused("figure|pages")
                self.assertFalse(self.target.exists())
        self.model = copy.deepcopy(original)
        self.model["pages"][0]["sections"][0]["blocks"].append(copy.deepcopy(self.block))
        self.write_report()
        self.assert_refused("exactly one")
        self.report.write_bytes(b'{"pages": [], "pages": []}')
        self.assert_refused("duplicate JSON key")
        self.assertEqual(self.calls, [])

    def test_docgen_full_validation_after_preparation_refuses_bad_table(self):
        self.model["pages"][0]["sections"][0]["blocks"][1]["rows"][0] = ["wrong"]
        self.write_report()
        self.assert_refused("expected 3 cells")
        self.assertFalse(self.target.exists())

    def test_native_drift_and_failed_conversion_leave_no_output(self):
        self.source.write_bytes(self.source_raw + b" ")
        self.assert_refused("rejected source")
        self.source.write_bytes(self.source_raw)
        self.fail_export = True
        self.assert_refused("converter failed")
        self.assertFalse(self.target.exists())
        self.fail_export = False
        self.fail_validate = True
        self.assert_refused("rejected source")
        self.assertFalse(self.target.exists())

    def test_native_manifest_digest_is_checked_even_if_native_call_claims_success(self):
        for name in ("diagram.svg", "foundry-manifest.json"):
            with self.subTest(name=name):
                original = (self.native / name).read_bytes()
                if name == "diagram.svg":
                    (self.native / name).write_bytes(original + b"changed")
                else:
                    manifest = json.loads(original)
                    manifest["files"][0]["sha256"] = "0" * 64
                    (self.native / name).write_bytes(json.dumps(manifest).encode())
                # Allow the boundary seam to claim success but retain the
                # manifest/file mismatch. Independent local checks reject it.
                altered = self.snapshot(self.native)
                self.native_snapshot = altered
                self.assert_refused("native manifest: file digest")
                (self.native / name).write_bytes(original)
                self.native_snapshot = self.snapshot(self.native)

    def test_existing_output_and_symlinks_never_overwritten(self):
        self.target.mkdir()
        sentinel = self.target / "sentinel"
        sentinel.write_text("keep")
        self.assert_refused("already exists")
        self.assertEqual(sentinel.read_text(), "keep")
        shutil.rmtree(self.target)
        self.target.symlink_to(self.root / "absent", target_is_directory=True)
        self.assert_refused("already exists")
        self.assertTrue(self.target.is_symlink())
        self.assertFalse((self.root / "absent").exists())

    def test_unsafe_input_symlinks_and_native_inventory(self):
        actual = self.source.with_name("actual.json")
        self.source.rename(actual)
        self.source.symlink_to(actual)
        self.assert_refused("regular file")
        self.source.unlink()
        actual.rename(self.source)
        svg = self.native / "diagram.svg"
        actual = self.root / "real.svg"
        svg.rename(actual)
        svg.symlink_to(actual)
        self.assert_refused("regular file")
        svg.unlink()
        actual.rename(svg)
        (self.native / "extra").write_bytes(b"extra")
        self.assert_refused("intact generated")
        self.assertFalse(self.target.exists())

    def test_handoff_inventory_extra_or_symlink_drift(self):
        handoff.prepare(self.args)
        extra = self.target / "unrelated"
        extra.write_text("not read")
        self.assert_refused("inventory differs", prepare=False)
        extra.unlink()
        (self.target / "empty").mkdir()
        self.assert_refused("inventory differs", prepare=False)
        (self.target / "empty").rmdir()
        png_path = self.target / "figures/order.png"
        png_path.unlink()
        png_path.symlink_to(self.report)
        self.assert_refused("regular files", prepare=False)

    def test_wrong_tool_hash_version_and_invalid_png(self):
        self.args.inkscape_sha256 = "0" * 64
        self.assert_refused("identity mismatch")
        self.assertEqual(self.calls, [])
        self.args.inkscape_sha256 = handoff.digest(self.bin["inkscape"].read_bytes())["sha256"]
        self.args.inkscape_version = "Inkscape different"
        self.assert_refused("version mismatch")
        self.args.inkscape_version = "Inkscape 1.4 test seam"
        self.png = self.png[:-4]
        self.assert_refused("incomplete PNG")
        self.assertFalse(self.target.exists())

    def test_receipt_missing_extra_duplicate_or_changed_bytes_refuse(self):
        handoff.prepare(self.args)
        path = self.target / "receipt.json"
        valid = path.read_bytes()
        data = json.loads(valid)
        for invalid in (b'{}', b'{"receiptVersion": "wrong", "receiptVersion": "wrong"}',
                        handoff.json_file({**data, "extra": "unexpected"}),
                        handoff.json_file({**data, "receiptVersion": "other/v1"})):
            with self.subTest(invalid=invalid[:50]):
                path.write_bytes(invalid)
                self.assert_refused("receipt.json differs", prepare=False)
        path.write_bytes(valid)
        handoff.check(self.args)


if __name__ == "__main__":
    unittest.main()
