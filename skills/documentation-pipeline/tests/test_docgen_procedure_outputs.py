from html.parser import HTMLParser
from itertools import accumulate
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile


SKILL = Path(__file__).resolve().parents[1]
EXAMPLE = SKILL / "examples" / "field-notes.json"
TITLE = "Send the weekly trail update"
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# Freeze the independently reviewed reader instructions, not a selection of
# whatever the model or another renderer happened to emit.
STEPS = (
    "Open This week in Field Notes.",
    "Set the status and observation date for each trail.",
    "Select Preview and check each restriction against the field observation.",
    "Select Publish.",
)


class ProcedureList(HTMLParser):
    """Collect every item and its source span from native ordered lists."""

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.line_offsets = [0, *accumulate(map(len, source.splitlines(keepends=True)))]
        self.lists = []
        self.items = []
        self.spans = []
        self.active = False
        self.item = None
        self.feed(source)
        self.close()
        if self.active or self.item is not None:
            raise ValueError("unclosed procedure list or item")

    def source_offset(self):
        line, column = self.getpos()
        return self.line_offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "ol":
            if self.active:
                raise ValueError("nested ordered procedure list")
            self.lists.append(attrs)
            self.active = True
        elif self.active and tag == "ul":
            raise ValueError("nested procedure list")
        elif self.active and tag == "li":
            if self.item is not None or "value" in attrs:
                raise ValueError("nested item or explicit procedure item numbering")
            self.item = []
            self.start = self.source_offset()

    def handle_data(self, data):
        if self.item is not None:
            self.item.append(data)
        elif self.active and data.strip():
            raise ValueError("procedure list text outside an item")

    def handle_endtag(self, tag):
        if self.active and tag == "li":
            if self.item is None:
                raise ValueError("closing procedure item without opening item")
            # HTML line wraps are presentation whitespace, not a new step.
            self.items.append(" ".join("".join(self.item).split()))
            self.spans.append((self.start, self.source.index(">", self.source_offset()) + 1))
            self.item = None
        elif tag == "ol":
            if not self.active or self.item is not None:
                raise ValueError("closing incomplete procedure list")
            self.active = False


def word_text(paragraph):
    return "".join(node.text or "" for node in paragraph.iter(WORD + "t"))


def property_value(element, path):
    value = element.find(path)
    return value.get(WORD + "val") if value is not None else None


def swap_middle(source, spans):
    """Swap the complete second and third native nodes, not their formatting."""
    _, (a, b), (c, d), _ = spans
    if not 0 <= a < b <= c < d <= len(source):
        raise ValueError("procedure nodes are not distinct ordered spans")
    return source[:a] + source[c:d] + source[b:c] + source[a:b] + source[d:]


@unittest.skipUnless(shutil.which("pandoc"), "Pandoc is required for integration exports")
class ProcedureOutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.directory = Path(directory.name)
        cls.output = cls.directory / "output"
        subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / "docgen.py"), "build",
             str(EXAMPLE), "--out", str(cls.output), "--format", "html", "--format", "docx"],
            check=True, capture_output=True, text=True,
        )
        cls.html_path = cls.output / "html" / "send-update.html"
        cls.word_path = cls.output / "publication.docx"

    def html_procedure(self, path):
        parsed = ProcedureList(path.read_text(encoding="utf-8"))
        self.assertEqual(len(parsed.lists), 1)
        attrs = parsed.lists[0]
        self.assertEqual(attrs.get("type", "1"), "1")
        self.assertEqual(attrs.get("start", "1"), "1")
        self.assertNotIn("reversed", attrs)
        self.assertEqual(len(parsed.items), 4)
        return parsed

    def assert_html_order(self, path):
        self.assertEqual(tuple(self.html_procedure(path).items), STEPS,
                         "procedure instruction order")

    def word_procedure(self, path):
        with ZipFile(path) as publication:
            document = ET.fromstring(publication.read("word/document.xml"))
            numbering = ET.fromstring(publication.read("word/numbering.xml"))
        body = list(document.find(WORD + "body"))
        headings = [index for index, p in enumerate(body) if p.tag == WORD + "p"
                    and property_value(p, WORD + "pPr/" + WORD + "pStyle") == "Heading1"]
        titles = [index for index in headings if word_text(body[index]) == TITLE]
        self.assertEqual(len(titles), 1, "procedure page must have one Heading1")
        start = titles[0]
        following = [index for index in headings if index > start]
        self.assertTrue(following, "the procedure must be bounded by the next page heading")
        page = body[start + 1:following[0]]
        num_path = WORD + "pPr/" + WORD + "numPr"
        # Count all native numbered paragraphs in this page, not paragraphs
        # filtered by their resemblance to one of the expected instructions.
        paragraphs = [p for child in page for p in child.iter(WORD + "p")
                      if p.find(num_path) is not None]
        self.assertEqual(len(paragraphs), 4)
        self.assertTrue(all(p in page for p in paragraphs), "list must be directly in page")
        indices = [page.index(p) for p in paragraphs]
        self.assertEqual(indices, list(range(indices[0], indices[0] + 4)),
                         "procedure list must be contiguous")
        ids = [property_value(p, num_path + "/" + WORD + "numId") for p in paragraphs]
        self.assertEqual(len(set(ids)), 1, "one native numbering group")
        num_id = ids[0]
        self.assertTrue(num_id and num_id.isdecimal() and int(num_id) > 0)
        self.assertEqual([property_value(p, num_path + "/" + WORD + "ilvl")
                          for p in paragraphs], ["0"] * 4)
        # A reused number ID elsewhere could continue the series instead of
        # starting at one. This fixture has only one procedure group.
        group = [p for p in document.iter(WORD + "p")
                 if property_value(p, num_path + "/" + WORD + "numId") == num_id]
        self.assertEqual(group, paragraphs)
        definitions = [num for num in numbering.findall(WORD + "num")
                       if num.get(WORD + "numId") == num_id]
        self.assertEqual(len(definitions), 1)
        definition = definitions[0]
        abstract_id = property_value(definition, WORD + "abstractNumId")
        abstracts = [n for n in numbering.findall(WORD + "abstractNum")
                     if n.get(WORD + "abstractNumId") == abstract_id]
        self.assertEqual(len(abstracts), 1)
        levels = [lvl for lvl in abstracts[0].findall(WORD + "lvl")
                  if lvl.get(WORD + "ilvl") == "0"]
        self.assertEqual(len(levels), 1)
        level = levels[0]
        overrides = [lvl for lvl in definition.findall(WORD + "lvlOverride")
                     if lvl.get(WORD + "ilvl") == "0"]
        self.assertLessEqual(len(overrides), 1)
        override_start = None
        if overrides:
            replacement = overrides[0].find(WORD + "lvl")
            if replacement is not None:
                level = replacement
            override_start = property_value(overrides[0], WORD + "startOverride")
        self.assertEqual(property_value(level, WORD + "numFmt"), "decimal")
        self.assertEqual(property_value(level, WORD + "lvlText"), "%1.")
        self.assertEqual(override_start or property_value(level, WORD + "start"), "1")
        return document, paragraphs

    def assert_word_order(self, path):
        _, paragraphs = self.word_procedure(path)
        self.assertEqual(tuple(map(word_text, paragraphs)), STEPS,
                         "procedure instruction order")

    def test_native_html_instruction_order(self):
        self.assert_html_order(self.html_path)

    def test_native_word_instruction_order(self):
        self.assert_word_order(self.word_path)

    def test_html_oracle_rejects_swapped_middle_items(self):
        parsed = self.html_procedure(self.html_path)
        mutant = self.directory / "swapped-procedure.html"
        mutant.write_text(swap_middle(parsed.source, parsed.spans), encoding="utf-8")
        self.assertEqual(tuple(self.html_procedure(mutant).items),
                         (STEPS[0], STEPS[2], STEPS[1], STEPS[3]))
        with self.assertRaisesRegex(AssertionError, "procedure instruction order"):
            self.assert_html_order(mutant)

    def test_word_oracle_rejects_swapped_middle_paragraphs(self):
        document, paragraphs = self.word_procedure(self.word_path)
        mutant = self.directory / "swapped-procedure.docx"
        with ZipFile(self.word_path) as source, ZipFile(mutant, "w") as output:
            xml = source.read("word/document.xml")
            # Map every actual paragraph to its byte span in the original
            # Pandoc XML; preserve namespaces, list markup and all other bytes.
            all_paragraphs = list(document.iter(WORD + "p"))
            spans = [m.span() for m in re.finditer(rb"<w:p(?:\s[^>]*)?>.*?</w:p>", xml, re.S)]
            self.assertEqual(len(spans), len(all_paragraphs))
            chosen = [spans[all_paragraphs.index(p)] for p in paragraphs]
            swapped = swap_middle(xml, chosen)
            for info in source.infolist():
                output.writestr(info, swapped if info.filename == "word/document.xml"
                                else source.read(info.filename))
        with ZipFile(self.word_path) as original, ZipFile(mutant) as modified:
            self.assertEqual(modified.namelist(), original.namelist())
            for info in original.infolist():
                if info.filename != "word/document.xml":
                    self.assertEqual(modified.read(info.filename), original.read(info.filename))
        _, paragraphs = self.word_procedure(mutant)
        self.assertEqual(tuple(map(word_text, paragraphs)),
                         (STEPS[0], STEPS[2], STEPS[1], STEPS[3]))
        with self.assertRaisesRegex(AssertionError, "procedure instruction order"):
            self.assert_word_order(mutant)
