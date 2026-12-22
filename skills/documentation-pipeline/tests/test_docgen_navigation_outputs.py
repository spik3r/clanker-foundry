from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile


SKILL = Path(__file__).resolve().parents[1]
EXAMPLE = SKILL / "examples" / "field-notes.json"
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# Freeze the reviewed navigation contract independently of generated paths,
# labels, links or any other renderer output.
ROOT = "Weekly trail status"
UPDATE = "Send the weekly trail update"
MAP = "How trail status reaches the map"
HTML_PAGES = {
    "trail-status.html": (ROOT, (
        (UPDATE, "send-update.html"),
        (MAP, "how-status-reaches-the-map.html"),
    )),
    "send-update.html": (UPDATE, (("Back to Weekly trail status", "trail-status.html"),)),
    "how-status-reaches-the-map.html": (MAP, (("Back to Weekly trail status", "trail-status.html"),)),
}
WORD_LINKS = ((ROOT, UPDATE, UPDATE), (ROOT, MAP, MAP))


class Navigation(HTMLParser):
    """Collect all anchors and H1 labels, including wrapped visible text."""

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.headings = []
        self.link = None
        self.heading = None
        self.feed(source)
        self.close()
        if self.link is not None or self.heading is not None:
            raise ValueError("unclosed anchor or H1")

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            if self.link is not None:
                raise ValueError("nested anchors")
            self.link = (dict(attrs).get("href"), [])
        elif tag == "h1":
            if self.heading is not None:
                raise ValueError("nested H1")
            self.heading = []

    def handle_data(self, data):
        if self.link is not None:
            self.link[1].append(data)
        if self.heading is not None:
            self.heading.append(data)

    def handle_endtag(self, tag):
        if tag == "a":
            if self.link is None:
                raise ValueError("closing anchor without opening anchor")
            href, parts = self.link
            self.links.append((" ".join("".join(parts).split()), href))
            self.link = None
        elif tag == "h1":
            if self.heading is None:
                raise ValueError("closing H1 without opening H1")
            self.headings.append(" ".join("".join(self.heading).split()))
            self.heading = None


def word_text(element):
    return "".join(node.text or "" for node in element.iter(WORD + "t"))


def swap_targets(source, first, second):
    """Swap the two exact, unique target attributes without altering labels."""
    if first == second or source.count(first) != 1 or source.count(second) != 1:
        raise ValueError("navigation targets are not distinct unique attributes")
    a, b = sorted((source.index(first), source.index(second)))
    left, right = (first, second) if source[a:].startswith(first) else (second, first)
    return source[:a] + right + source[a + len(left):b] + left + source[b + len(right):]


@unittest.skipUnless(shutil.which("pandoc"), "Pandoc is required for integration exports")
class NavigationOutputTests(unittest.TestCase):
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
        cls.html = cls.output / "html"
        cls.word = cls.output / "publication.docx"

    def assert_html_navigation(self, path):
        self.assertEqual({name.name for name in path.glob("*.html")}, set(HTML_PAGES))
        pages = {name: Navigation((path / name).read_text(encoding="utf-8"))
                 for name in HTML_PAGES}
        for name, (title, links) in HTML_PAGES.items():
            page = pages[name]
            self.assertEqual(page.headings, [title], f"{name} unique H1")
            self.assertEqual(tuple(page.links), links, f"{name} navigation targets")
            # The href must reference an actual generated page with the
            # independently expected H1, never just a plausible path.
            for _, target in page.links:
                self.assertIn(target, pages)
                self.assertEqual(pages[target].headings, [HTML_PAGES[target][0]])

    def word_navigation(self, path):
        with ZipFile(path) as publication:
            document = ET.fromstring(publication.read("word/document.xml"))
        # Check all bookmark names for uniqueness, not just the two expected
        # links. Resolve destinations only through native Heading1 bookmarks.
        names = [mark.get(WORD + "name") for mark in document.iter(WORD + "bookmarkStart")]
        self.assertTrue(all(names))
        self.assertEqual(len(names), len(set(names)), "duplicate Word bookmark")
        headings = []
        heading_bookmarks = {}
        links = []
        page = None
        for paragraph in document.iter(WORD + "p"):
            style = paragraph.find(WORD + "pPr/" + WORD + "pStyle")
            if style is not None and style.get(WORD + "val") == "Heading1":
                page = word_text(paragraph)
                headings.append(page)
                marks = list(paragraph.iter(WORD + "bookmarkStart"))
                self.assertEqual(len(marks), 1, f"{page} unique native heading bookmark")
                heading_bookmarks[marks[0].get(WORD + "name")] = page
            for link in paragraph.iter(WORD + "hyperlink"):
                anchor = link.get(WORD + "anchor")
                self.assertIn(anchor, names, "Word anchor must name an actual bookmark")
                links.append((page, word_text(link), anchor))
        self.assertEqual(headings, [ROOT, UPDATE, MAP], "Word publication page headings")
        self.assertEqual(len(links), 2, "all native Word hyperlinks")
        self.assertEqual(len(list(document.iter(WORD + "hyperlink"))), len(links),
                         "all Word hyperlinks must be in identified page paragraphs")
        return heading_bookmarks, links

    def assert_word_navigation(self, path):
        bookmarks, links = self.word_navigation(path)
        resolved = []
        for page, label, anchor in links:
            self.assertIn(anchor, bookmarks, "Word target must be a Heading1 bookmark")
            resolved.append((page, label, bookmarks[anchor]))
        self.assertEqual(tuple(resolved), WORD_LINKS, "Word navigation targets")

    def test_html_page_links_resolve_to_expected_destinations(self):
        self.assert_html_navigation(self.html)

    def test_word_links_resolve_to_expected_native_heading_bookmarks(self):
        self.assert_word_navigation(self.word)

    def test_html_oracle_rejects_swapped_href_values(self):
        copy = self.directory / "swapped-html"
        shutil.copytree(self.html, copy)
        root = copy / "trail-status.html"
        original = root.read_bytes()
        a = b'href="send-update.html"'
        b = b'href="how-status-reaches-the-map.html"'
        swapped = swap_targets(original, a, b)
        self.assertNotEqual(swapped, original)
        self.assertEqual(swap_targets(swapped, a, b), original)
        root.write_bytes(swapped)
        with self.assertRaisesRegex(AssertionError, "trail-status.html navigation targets"):
            self.assert_html_navigation(copy)
        self.assert_html_navigation(self.html)

    def test_word_oracle_rejects_swapped_native_anchor_values(self):
        swapped_path = self.directory / "swapped-publication.docx"
        _, links = self.word_navigation(self.word)
        a, b = (f'w:anchor="{anchor}"'.encode("utf-8") for _, _, anchor in links)
        with ZipFile(self.word) as original, ZipFile(swapped_path, "w") as swapped:
            raw = original.read("word/document.xml")
            mutated = swap_targets(raw, a, b)
            self.assertNotEqual(mutated, raw)
            self.assertEqual(swap_targets(mutated, a, b), raw)
            for member in original.infolist():
                payload = mutated if member.filename == "word/document.xml" else original.read(member.filename)
                swapped.writestr(member, payload)
        with ZipFile(self.word) as original, ZipFile(swapped_path) as swapped:
            self.assertEqual(original.namelist(), swapped.namelist())
            for name in original.namelist():
                if name != "word/document.xml":
                    self.assertEqual(original.read(name), swapped.read(name), name)
        with self.assertRaisesRegex(AssertionError, "Word navigation targets"):
            self.assert_word_navigation(swapped_path)
        self.assert_word_navigation(self.word)
