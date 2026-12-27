import json
from pathlib import Path
import posixpath
import re
import shutil
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import zlib


SKILL = Path(__file__).resolve().parents[1]
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DRAWING = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
WORD_DRAWING = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
OFFICE_RELATIONSHIPS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE = "{http://schemas.openxmlformats.org/package/2006/relationships}"
# The description on wp:docPr only. The picture's own pic:cNvPr also has a descr.
DESCRIPTION = re.compile(rb'(<wp:docPr\b[^>]*?)( descr="([^"]*)")')


def png(red, green, blue):
    """Return a valid 8 by 4 pixel PNG of one colour."""
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))

    rows = (b"\0" + bytes((red, green, blue)) * 8) * 4
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 4, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


# Fictional authored content, in publication order. The expectations below come
# from these literals, never from the exported document.
AMBER = png(240, 160, 0)
TEAL = png(0, 128, 128)
FIGURES = (
    ("amber.png", AMBER, 'Amber marker [north gate] & a sign reading "Slow down".',
     "The north gate marker."),
    ("teal.png", TEAL, "Teal marker beside the footbridge, with the south gate closed.",
     "The footbridge marker."),
)
DESCRIPTIONS = {image: description for _, image, description, _ in FIGURES}
TABLE = [["Marker", "Meaning"], ["Amber", "Take care"], ["Teal", "Gate closed"]]
MODEL = {
    "profileVersion": "documentation/v1",
    "audience": "Fictional trail volunteers",
    "readerTasks": ["Look up a marker.", "Compare the markers.", "Find a closed gate."],
    "pages": [{
        "id": "trail-markers",
        "title": "Trail markers",
        "summary": "Look up what each fictional marker means.",
        "sections": [{
            "heading": "What does each marker mean?",
            "blocks": [
                {"type": "table", "columns": TABLE[0], "rows": TABLE[1:]},
                *({"type": "figure", "kind": "image", "path": name, "alt": description,
                   "caption": caption} for name, _, description, caption in FIGURES),
            ],
        }],
    }],
}


def text(element):
    return "".join(node.text or "" for node in element.iter(WORD + "t"))


@unittest.skipUnless(shutil.which("pandoc"), "Pandoc is required for integration exports")
class ImageDescriptionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.directory = Path(directory.name)
        for name, image, _, _ in FIGURES:
            (cls.directory / name).write_bytes(image)
        model = cls.directory / "model.json"
        model.write_text(json.dumps(MODEL), encoding="utf-8")
        output = cls.directory / "output"
        subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / "docgen.py"), "build",
             str(model), "--out", str(output), "--format", "docx"],
            check=True, capture_output=True, text=True,
        )
        cls.word = output / "publication.docx"

    def drawings(self, path):
        """Pair each drawing's description with the image that drawing embeds."""
        with ZipFile(path) as publication:
            document = ET.fromstring(publication.read("word/document.xml"))
            relationships = ET.fromstring(publication.read("word/_rels/document.xml.rels"))
            targets = {}
            for relationship in relationships.iter(PACKAGE + "Relationship"):
                self.assertNotIn(relationship.get("Id"), targets, "duplicate relationship")
                targets[relationship.get("Id")] = relationship
            pairs = []
            for drawing in document.iter(WORD + "drawing"):
                [properties] = drawing.iter(WORD_DRAWING + "docPr")
                [blip] = drawing.iter(DRAWING + "blip")
                relationship = targets[blip.get(f"{{{OFFICE_RELATIONSHIPS}}}embed")]
                self.assertEqual(relationship.get("Type"), OFFICE_RELATIONSHIPS + "/image")
                self.assertNotEqual(relationship.get("TargetMode"), "External")
                # Targets are relative to word/, or absolute within the package.
                part = posixpath.normpath(posixpath.join("/word", relationship.get("Target")))
                pairs.append((properties.get("descr"), publication.read(part.lstrip("/"))))
        return pairs

    def assert_descriptions(self, path):
        for description, image in self.drawings(path):
            self.assertEqual(description, DESCRIPTIONS[image], "Word image description")

    def assert_media(self, path):
        self.assertEqual([image for _, image in self.drawings(path)], [AMBER, TEAL],
                         "Word drawing media")

    def assert_captions_and_table(self, path):
        with ZipFile(path) as publication:
            body = ET.fromstring(publication.read("word/document.xml")).find(WORD + "body")
        blocks = list(body)
        captions = [text(following) for block, following in zip(blocks, blocks[1:])
                    if block.find(".//" + WORD + "drawing") is not None]
        self.assertEqual(captions, [caption for *_, caption in FIGURES], "Word captions")
        tables = [[[text(cell) for cell in row.iter(WORD + "tc")]
                   for row in table.iter(WORD + "tr")] for table in body.iter(WORD + "tbl")]
        self.assertEqual(tables, [TABLE], "Word table")

    def changed_copy(self, name, change):
        """Copy the export, passing both encoded descriptions through change.

        A None result removes that attribute. Nothing else in the copy differs.
        """
        path = self.directory / name
        with ZipFile(self.word) as original, ZipFile(path, "w") as changed:
            raw = original.read("word/document.xml")
            values = [match[3] for match in DESCRIPTION.finditer(raw)]
            self.assertEqual(len(values), 2, "descriptions to change")
            replacements = iter(change(*values))

            def replace(match):
                value = next(replacements)
                return match[1] + (b"" if value is None else b' descr="' + value + b'"')

            mutated = DESCRIPTION.sub(replace, raw)
            self.assertTrue(mutated != raw, "the copy must differ")
            self.assertTrue(DESCRIPTION.sub(rb"\1", mutated) == DESCRIPTION.sub(rb"\1", raw),
                            "only descriptions may differ")
            for member in original.infolist():
                payload = mutated if member.filename == "word/document.xml" else original.read(member)
                changed.writestr(member, payload)
        return path

    def assert_only_descriptions_rejected(self, path):
        with self.assertRaisesRegex(AssertionError, "Word image description"):
            self.assert_descriptions(path)
        self.assert_media(path)
        self.assert_captions_and_table(path)

    def test_each_drawing_describes_its_own_image(self):
        self.assert_media(self.word)
        self.assert_descriptions(self.word)

    def test_captions_and_table_survive_export(self):
        self.assert_captions_and_table(self.word)

    def test_oracle_rejects_removed_description(self):
        for name, change in (("first", lambda a, b: (None, b)), ("second", lambda a, b: (a, None))):
            with self.subTest(name):
                path = self.changed_copy(f"removed-{name}.docx", change)
                self.assert_only_descriptions_rejected(path)

    def test_oracle_rejects_altered_description(self):
        for name, change in (("first", lambda a, b: (a[:-1], b)), ("second", lambda a, b: (a, b[:-1]))):
            with self.subTest(name):
                path = self.changed_copy(f"altered-{name}.docx", change)
                self.assert_only_descriptions_rejected(path)

    def test_oracle_rejects_swapped_descriptions(self):
        path = self.changed_copy("swapped.docx", lambda a, b: (b, a))
        # Both strings and both images remain, so a whole-document check passes.
        descriptions, images = zip(*self.drawings(path))
        self.assertCountEqual(descriptions, DESCRIPTIONS.values())
        self.assertCountEqual(images, DESCRIPTIONS)
        self.assert_only_descriptions_rejected(path)
