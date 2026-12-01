import copy
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from zipfile import ZipFile

SKILL = Path(__file__).resolve().parents[1]
EXAMPLE = SKILL / "examples" / "field-notes.json"
sys.path.insert(0, str(SKILL / "scripts"))
import docgen

WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


class Tags(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def attributes(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]


class DocgenTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.model = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.input = self.directory / "model.json"
        self.output = self.directory / "output"
        shutil.copy(EXAMPLE.with_name("status-flow.png"), self.directory)

    def load(self, model=None):
        self.input.write_text(json.dumps(self.model if model is None else model), encoding="utf-8")
        return docgen.load_model(self.input)

    def test_starter_and_example_validate(self):
        docgen.load_model(SKILL / "assets" / "model.json")
        docgen.load_model(EXAMPLE)

    def test_finds_media_beside_symlinked_model_source(self):
        installed = self.directory / "installed"
        installed.mkdir()
        model_link = installed / "field-notes.json"
        model_link.symlink_to(EXAMPLE)
        docgen.build(docgen.load_model(model_link), self.output, {"markdown"})
        self.assertEqual(
            (self.output / "markdown" / "assets" / "status-flow.png").read_bytes(),
            EXAMPLE.with_name("status-flow.png").read_bytes(),
        )

    def test_refuses_invalid_model(self):
        def mutate_page(field, value, index=0):
            self.model["pages"][index][field] = value

        changes = (
            ("unknown field", lambda: mutate_page("draft", True)),
            ("expected nonempty text", lambda: mutate_page("title", "")),
            ("duplicate ID", lambda: mutate_page("id", "trail-status", 1)),
            ("exactly one page", lambda: mutate_page("parent", "send-update")),
            ("unknown parent", lambda: mutate_page("parent", "missing", 1)),
            ("parent cycle", lambda: mutate_page("parent", "send-update", 1)),
            ("duplicate or reserved heading", lambda: self.model["pages"][0]["sections"].append(
                copy.deepcopy(self.model["pages"][0]["sections"][0]))),
            ("expected 2 cells", lambda: self.model["pages"][0]["sections"][0]["blocks"][0]["rows"].append(["X"])),
            ("expected nonempty text", lambda: self.model["pages"][1]["sections"][1]["blocks"][0]["items"].append(8)),
            ("absolute HTTP", lambda: self.model["pages"][0]["sections"][0]["blocks"].append({
                "type": "links", "items": [{"label": "File", "url": "file:///etc/hosts"}],
            })),
        )
        original = copy.deepcopy(self.model)
        for message, change in changes:
            with self.subTest(message=message):
                self.model = copy.deepcopy(original)
                change()
                with self.assertRaisesRegex(docgen.ModelError, message):
                    self.load()
        self.input.write_text('{"pages": [], "pages": []}', encoding="utf-8")
        with self.assertRaisesRegex(docgen.ModelError, "duplicate JSON key"):
            docgen.load_model(self.input)

    def test_refuses_bad_figure_paths_and_files(self):
        figure = self.model["pages"][2]["sections"][0]["blocks"][0]
        outside = self.directory.parent / ("outside-" + self.directory.name + ".png")
        shutil.copy(EXAMPLE.with_name("status-flow.png"), outside)
        self.addCleanup(outside.unlink)
        (self.directory / "escape.png").symlink_to(outside)
        (self.directory / "fake.png").write_text("not PNG", encoding="utf-8")
        for path, message in (
            ("../status-flow.png", "relative lowercase"),
            ("escape.png", "inside the model directory"),
            ("missing.png", "cannot read image"),
            ("fake.png", "image signature"),
        ):
            with self.subTest(path=path):
                figure["path"] = path
                with self.assertRaisesRegex(docgen.ModelError, message):
                    self.load()

    def test_markdown_cli_uses_local_links_and_assets_without_converters(self):
        result = subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / "docgen.py"), "build",
             str(EXAMPLE), "--out", str(self.output), "--format", "markdown"],
            capture_output=True, text=True, env={"PATH": ""}, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([entry.name for entry in self.output.iterdir()], ["markdown"])
        markdown = self.output / "markdown"
        root = (markdown / "trail-status.md").read_text(encoding="utf-8")
        self.assertIn("](send-update.md)", root)
        self.assertIn("| Status | When to use it |", root)
        procedure = (markdown / "send-update.md").read_text(encoding="utf-8")
        self.assertIn("4. Select Publish.", procedure)
        self.assertIn("](trail-status.md)", procedure)
        diagram = (markdown / "how-status-reaches-the-map.md").read_text(encoding="utf-8")
        self.assertIn("](assets/status-flow.png)", diagram)
        self.assertEqual(
            (markdown / "assets" / "status-flow.png").read_bytes(),
            EXAMPLE.with_name("status-flow.png").read_bytes(),
        )
        with self.assertRaisesRegex(docgen.ModelError, "already exists"):
            docgen.build(docgen.load_model(EXAMPLE), self.output, {"markdown"})

    def test_failed_conversion_leaves_no_partial_bundle(self):
        with patch.object(docgen.shutil, "which", return_value="/usr/bin/pandoc"):
            with patch.object(docgen, "convert", side_effect=docgen.ModelError("failed")):
                with self.assertRaisesRegex(docgen.ModelError, "failed"):
                    docgen.build(self.load(), self.output, {"markdown", "html"})
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.directory.glob(".docgen-*")))

    @unittest.skipUnless(shutil.which("pandoc"), "Pandoc is required for integration exports")
    def test_html_and_word_preserve_structure_and_literal_text(self):
        self.model["language"] = "en-AU"
        self.model["pages"][0]["sections"][0]["heading"] = "Page send update"
        blocks = self.model["pages"][0]["sections"][0]["blocks"]
        blocks.extend([
            {"type": "text", "text": "<script>bad()</script> & [literal] *text*"},
            {"type": "code", "language": "text", "code": "first line\n\x60\x60\x60\nlast line"},
            {"type": "links", "items": [{"label": "An example", "url": "https://example.com/(notes)?a=1&b=2"}]},
        ])
        blocks[0]["rows"].append(["Literal pipe", "A | B"])
        docgen.build(self.load(), self.output, {"html", "docx"})

        root = Tags(self.output / "html" / "trail-status.html")
        self.assertEqual(root.attributes("html")[0]["lang"], "en-AU")
        self.assertFalse(root.attributes("script"))
        self.assertEqual(len(root.attributes("h1")), 1)
        self.assertEqual(len(root.attributes("table")), 1)
        procedure = Tags(self.output / "html" / "send-update.html")
        self.assertEqual(len(procedure.attributes("ol")), 1)
        self.assertIn({"href": "send-update.html"}, root.attributes("a"))
        self.assertIn({"href": "https://example.com/(notes)?a=1&b=2"}, root.attributes("a"))
        self.assertIn("A | B", (self.output / "html" / "trail-status.html").read_text())
        figure = Tags(self.output / "html" / "how-status-reaches-the-map.html")
        image = figure.attributes("img")[0]
        self.assertTrue(image["src"].startswith("data:image/png;base64,"))
        self.assertTrue(image["alt"].startswith("Field Notes collects field observations"))

        with ZipFile(self.output / "publication.docx") as publication:
            document = ET.fromstring(publication.read("word/document.xml"))
            text = list(document.itertext())
            self.assertIn("Send the weekly trail update", text)
            self.assertIn("Weekly trail status", text)
            self.assertIn("A | B", text)
            self.assertIsNotNone(document.find(f".//{{{WORD}}}tbl"))
            self.assertIsNotNone(document.find(f".//{{{WORD}}}numPr"))
            self.assertTrue(any(name.startswith("word/media/") for name in publication.namelist()))
            bookmarks = {
                mark.get(f"{{{WORD}}}name"): "".join(paragraph.itertext())
                for paragraph in document.iter(f"{{{WORD}}}p")
                for mark in paragraph.iter(f"{{{WORD}}}bookmarkStart")
            }
            anchors = {link.get(f"{{{WORD}}}anchor")
                       for link in document.iter(f"{{{WORD}}}hyperlink")} - {None}
            self.assertEqual({bookmarks[anchor] for anchor in anchors},
                             {"Send the weekly trail update", "How trail status reaches the map"})

    @unittest.skipUnless(shutil.which("pandoc") and shutil.which("typst"),
                         "Pandoc and Typst are required for PDF export")
    def test_pdf_export(self):
        self.model["language"] = "en-AU"
        docgen.build(self.load(), self.output, {"pdf"})
        self.assertEqual([entry.name for entry in self.output.iterdir()], ["publication.pdf"])
        self.assertTrue((self.output / "publication.pdf").read_bytes().startswith(b"%PDF-"))
