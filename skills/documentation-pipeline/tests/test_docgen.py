from base64 import b64decode
import copy
import os
from html.parser import HTMLParser
import json
from pathlib import Path
import re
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
        self.assertEqual(
            re.findall(r"^[1-9][0-9]*\. .+$", procedure, re.MULTILINE),
            [
                "1. Open This week in Field Notes.",
                "2. Set the status and observation date for each trail.",
                "3. Select Preview and check each restriction against the field observation.",
                "4. Select Publish.",
            ],
        )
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

    def test_converter_uses_a_private_pandoc_data_and_config_directory(self):
        with patch.dict(os.environ, {
            "HOME": "/user/home",
            "XDG_CONFIG_HOME": "/user/config",
            "PANDOC_DATA_DIR": "/user/pandoc-data",
            "PANDOC_DATA_DIRS": "/shared/pandoc-data",
        }):
            with patch.object(docgen.subprocess, "run",
                              return_value=subprocess.CompletedProcess([], 0, "", "")) as run:
                docgen.convert(self.directory, self.input, "--to=html5")

        command = run.call_args.args[0]
        env = run.call_args.kwargs["env"]
        data_dir = self.directory / ".pandoc-data"
        home_dir = self.directory / ".pandoc-home"
        config_dir = self.directory / ".pandoc-config"
        self.assertIn(f"--data-dir={data_dir}", command)
        self.assertEqual(env["PANDOC_DATA_DIR"], str(data_dir))
        self.assertEqual(env["HOME"], str(home_dir))
        self.assertEqual(env["USERPROFILE"], str(home_dir))
        self.assertEqual(env["APPDATA"], str(config_dir))
        self.assertEqual(env["XDG_CONFIG_HOME"], str(config_dir))
        self.assertNotIn("PANDOC_DATA_DIRS", env)
        self.assertTrue(all(path.is_dir() for path in (data_dir, home_dir, config_dir)))
        self.assertEqual(run.call_args.kwargs["cwd"], self.directory)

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
            self._assert_word_bookmarks(document, "Weekly trail status", "Page send update",
                                        external_labels=["An example"])

    @unittest.skipUnless(shutil.which("pandoc"), "Pandoc is required for integration exports")
    def test_author_braces_are_literal_in_document_headings(self):
        title, heading = "Writing a CSS class {.draft}", "Use the revision label {.revision}"
        self.model["pages"][0]["title"] = title
        self.model["pages"][0]["sections"][0]["heading"] = heading
        docgen.build(self.load(), self.output, {"html", "docx"})

        html = self.output / "html"
        page = html / "trail-status.html"
        root = " ".join(page.read_text(encoding="utf-8").split())
        self.assertIn(f">{title}</h1>", root)
        self.assertIn(f">{heading}</h2>", root)
        self.assertNotIn("draft", Tags(page).attributes("h1")[0].get("class", "").split())
        self.assertIn(f' href="trail-status.html">Back to {title}</a>',
                      " ".join((html / "send-update.html").read_text(encoding="utf-8").split()))

        with ZipFile(self.output / "publication.docx") as publication:
            doc = ET.fromstring(publication.read("word/document.xml"))
        self._assert_word_bookmarks(doc, title, heading)

    def _assert_word_bookmarks(self, document, title, heading, *, external_labels=()):
        # These variants change the stock navigation fixture's title or add
        # an external link. Check both heading levels against their own text.
        w = f"{{{WORD}}}"
        rel = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

        def text(nodes):
            return "".join(n.text or "" for n in nodes if n.tag == w + "t").strip()

        # Pair all ranges by numeric ID, including bookmarks without links.
        names, ids = set(), set()
        active, ends = [], {}
        for node in document.iter():
            if node.tag not in (w + "bookmarkStart", w + "bookmarkEnd"):
                continue
            value = node.get(w + "id", "").strip(" \t\r\n")
            self.assertRegex(value, r"^[+-]?[0-9]+\Z", "invalid bookmark ID")
            digits = value.lstrip("+-").lstrip("0") or "0"
            key = (value.startswith("-") and digits != "0", digits)
            if node.tag == w + "bookmarkStart":
                name = node.get(w + "name")
                self.assertTrue(name, "missing bookmark name")
                self.assertNotIn(name, names, "duplicate bookmark name")
                self.assertNotIn(key, ids, "duplicate bookmark ID")
                names.add(name)
                ids.add(key)
                active.append((key, node))
            else:
                self.assertTrue(active, "orphan bookmark end")
                expected, start = active.pop()
                self.assertEqual(key, expected, "mismatched bookmark end")
                ends[start] = node
        self.assertFalse(active, "unclosed bookmark")

        body = document.find(w + "body")
        self.assertIsNotNone(body)
        positions = {block: i for i, block in enumerate(body)}
        headings, pages = [], {}
        links, external = [], []
        section_starts = set()
        page = None
        section_end = {1: -1, 2: -1}
        for paragraph in document.iter(w + "p"):
            style = paragraph.find(w + "pPr/" + w + "pStyle")
            kind = style.get(w + "val") if style is not None else None
            if kind in ("Heading1", "Heading2"):
                level = 1 if kind == "Heading1" else 2
                self.assertIn(paragraph, positions, "expected top-level heading")
                index = positions[paragraph]
                for depth in range(level, 3):
                    self.assertLess(section_end[depth], index, "bookmark crosses next heading")
                nodes = list(paragraph.iter())
                label = text(nodes)
                headings.append((level, label))
                marks = list(paragraph.iter(w + "bookmarkStart"))
                for mark in marks:
                    end = ends[mark]
                    self.assertIn(end, nodes, "bookmark leaves heading paragraph")
                    covered = nodes[nodes.index(mark) + 1:nodes.index(end)]
                    self.assertEqual(text(covered), label, "incomplete heading range")

                # Older Pandoc places a section start immediately before the
                # heading and its paired end after the section body.
                if index and body[index - 1].tag == w + "bookmarkStart":
                    mark = body[index - 1]
                    self.assertIn(ends[mark], positions, "section end must be a body child")
                    section_starts.add(mark)
                    section_end[level] = positions[ends[mark]]
                    self.assertGreater(section_end[level], index, "empty section range")
                    marks.append(mark)
                self.assertEqual(len(marks), 1, f"unique bookmark for {label}")
                if level == 1:
                    page = label
                    pages[marks[0].get(w + "name")] = page

            for link in paragraph.iter(w + "hyperlink"):
                anchor = link.get(w + "anchor")
                if anchor is None:
                    self.assertTrue(link.get(rel), "missing hyperlink target")
                    external.append(text(link.iter()))
                else:
                    self.assertIsNone(link.get(rel), "ambiguous internal target")
                    links.append((page, text(link.iter()), anchor))

        self.assertEqual(set(body.findall(w + "bookmarkStart")), section_starts,
                         "unbound section bookmark")
        targets = ["Send the weekly trail update", "How trail status reaches the map"]
        self.assertEqual(headings[:2], [(1, title), (2, heading)])
        self.assertEqual(list(pages.values()), [title, *targets], "native page order")
        self.assertEqual(external, list(external_labels))
        self.assertEqual(len(list(document.iter(w + "hyperlink"))), len(links) + len(external))
        resolved = []
        for source, label, anchor in links:
            self.assertIn(anchor, pages, "target must name a Heading1 bookmark")
            resolved.append((source, label, pages[anchor]))
        self.assertEqual(resolved, [(title, target, target) for target in targets])

    def test_diagram_download_option_requires_html(self):
        result = subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / "docgen.py"), "build",
             str(EXAMPLE), "--out", str(self.output), "--format", "markdown",
             "--html-diagram-downloads"],
            capture_output=True, text=True, env={"PATH": ""}, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("requires HTML output", result.stderr)
        self.assertFalse(self.output.exists())

    @unittest.skipUnless(shutil.which("pandoc"), "Pandoc is required for HTML export")
    def test_opt_in_downloads_preserve_original_diagram_bytes(self):
        original = (self.directory / "status-flow.png").read_bytes()
        second = b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="
        )
        nested = self.directory / "other"
        nested.mkdir()
        (nested / "status-flow.png").write_bytes(second)
        blocks = self.model["pages"][2]["sections"][0]["blocks"]
        diagram = blocks[0]
        blocks += [
            {**diagram, "alt": "Other [diagram] <literal>", "path": "other/status-flow.png"},
            {**diagram, "kind": "chart"},
            {**diagram, "kind": "image"},
            {**diagram, "alt": "Repeated diagram"},
        ]
        data = self.load()
        plain = self.directory / "plain"
        docgen.build(data, plain, {"html", "markdown"})
        result = subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / "docgen.py"), "build",
             str(self.input), "--out", str(self.output), "--format", "markdown",
             "--format", "html", "--html-diagram-downloads"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(x.relative_to(plain) for x in plain.rglob("*")),
                         sorted(x.relative_to(self.output) for x in self.output.rglob("*")))
        filename = "how-status-reaches-the-map.html"
        for path in sorted(x.relative_to(plain) for x in plain.rglob("*") if x.is_file()):
            if path.name != filename:
                self.assertEqual((plain / path).read_bytes(), (self.output / path).read_bytes())
        old = Tags(plain / "html" / filename)
        new = Tags(self.output / "html" / filename)
        self.assertEqual(old.attributes("img"), new.attributes("img"))
        self.assertFalse(new.attributes("script"))
        self.assertEqual([a for a in new.attributes("a") if "download" not in a], old.attributes("a"))
        downloads = [a for a in new.attributes("a") if "download" in a]
        self.assertEqual(len(downloads), 3)
        for link, expected in zip(downloads, (original, second, original)):
            self.assertEqual(link["download"], "status-flow.png")
            scheme, encoded = link["href"].split(",", 1)
            self.assertEqual(scheme, "data:image/png;base64")
            self.assertEqual(b64decode(encoded, validate=True), expected)
        markup = (self.output / "html" / filename).read_text(encoding="utf-8")
        self.assertIn("Other [diagram] &lt;literal&gt;", markup)
        self.assertIn("@media print { .diagram-download { display: none !important; } }", markup)
        self.assertNotIn("diagram-download", (plain / "html" / filename).read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("pandoc") and shutil.which("typst"),
                         "Pandoc and Typst are required for PDF export")
    def test_pdf_export_preserves_the_root_title_as_literal_metadata(self):
        self.model["language"] = "en-AU"
        title = 'Trail "status" \\ path: café 日本語 😀 & <notes> = #panic("not Typst")'
        root = self.model["pages"].pop(0)
        root["title"] = title
        self.model["pages"].append(root)
        docgen.build(self.load(), self.output, {"pdf"})
        self.assertEqual([entry.name for entry in self.output.iterdir()], ["publication.pdf"])
        pdf = (self.output / "publication.pdf").read_bytes()
        self.assertTrue(pdf.startswith(b"%PDF-"))
        # The pinned Typst exporter writes an uncompressed XMP metadata packet.
        start = pdf.index(b"<x:xmpmeta ")
        end = pdf.index(b"</x:xmpmeta>", start) + len(b"</x:xmpmeta>")
        metadata = ET.fromstring(pdf[start:end])
        ns = {"dc": "http://purl.org/dc/elements/1.1/",
              "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#"}
        self.assertEqual(metadata.findtext(".//dc:title/rdf:Alt/rdf:li", namespaces=ns), title)
