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
        return self.document_navigation(document)

    def document_navigation(self, document):
        # Field Notes has nested section ranges or paragraph-local ranges.
        # Pair every marker in document order, including unlinked bookmarks.
        names = set()
        ids = set()
        ends = {}
        active = []
        for node in document.iter():
            if node.tag == WORD + "bookmarkStart":
                name = node.get(WORD + "name")
                key = node.get(WORD + "id")
                self.assertTrue(name and key, "missing Word bookmark name or ID")
                self.assertNotIn(name, names, "duplicate Word bookmark name")
                self.assertNotIn(key, ids, "duplicate Word bookmark ID")
                names.add(name)
                ids.add(key)
                active.append(key)
            elif node.tag == WORD + "bookmarkEnd":
                key = node.get(WORD + "id")
                self.assertTrue(active, "orphan Word bookmark end")
                self.assertEqual(active.pop(), key, "mismatched Word bookmark end")
                ends[key] = node
        self.assertFalse(active, "unclosed Word bookmark")

        body = document.find(WORD + "body")
        self.assertIsNotNone(body)
        blocks = {block: index for index, block in enumerate(body)}
        section_end = -1
        headings = []
        heading_bookmarks = {}
        links = []
        page = None
        for paragraph in document.iter(WORD + "p"):
            style = paragraph.find(WORD + "pPr/" + WORD + "pStyle")
            if style is not None and style.get(WORD + "val") == "Heading1":
                page = word_text(paragraph)
                headings.append(page)
                self.assertIn(paragraph, blocks, "expected top-level Word heading")
                index = blocks[paragraph]
                self.assertLess(section_end, index, "bookmark crosses a page heading")
                marks = list(paragraph.iter(WORD + "bookmarkStart"))
                for mark in marks:
                    self.assertIn(ends[mark.get(WORD + "id")], paragraph.iter(),
                                  "bookmark leaves its heading paragraph")
                # Some Pandoc versions wrap the whole section. Only its
                # immediately adjacent opening marker can name this heading.
                if index and body[index - 1].tag == WORD + "bookmarkStart":
                    section = body[index - 1]
                    end = ends[section.get(WORD + "id")]
                    self.assertIn(end, blocks, "section must close at body level")
                    section_end = blocks[end]
                    self.assertGreater(section_end, index, "empty heading range")
                    marks.append(section)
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
        self.assert_word_targets(*self.word_navigation(path))

    def assert_word_targets(self, bookmarks, links):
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

    def test_word_bookmark_ranges(self):
        # Independently authored Word fragments exercise both representations
        # even when the installed converter emits only one of them.
        def page(key, name, title, content, section):
            start = f'<w:bookmarkStart w:id="{key}" w:name="{name}"/>'
            end = f'<w:bookmarkEnd w:id="{key}"/>'
            style = '<w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
            run = f'<w:r><w:t>{title}</w:t></w:r>'
            if section:
                return f'{start}<w:p>{style}{run}</w:p>{content}{end}'
            return f'<w:p>{style}{start}{run}{end}</w:p>{content}'

        def check(pages):
            xml = f'<w:document xmlns:w="{WORD[1:-1]}"><w:body>{pages}</w:body></w:document>'
            self.assert_word_targets(*self.document_navigation(ET.fromstring(xml)))

        links = (f'<w:p><w:hyperlink w:anchor="send"><w:r><w:t>{UPDATE}</w:t></w:r>'
                 f'</w:hyperlink><w:hyperlink w:anchor="map"><w:r><w:t>{MAP}</w:t>'
                 '</w:r></w:hyperlink></w:p>')
        note = ('<w:p><w:bookmarkStart w:id="8" w:name="note"/>'
                '<w:r><w:t>Note</w:t></w:r><w:bookmarkEnd w:id="8"/></w:p>')
        for section in (True, False):
            root = page(7, "root", ROOT, links + note, section)
            update = page(3, "send", UPDATE, "", section)
            overview = page(5, "map", MAP, "", section)
            pages = root + update + overview
            with self.subTest(section=section):
                check(pages)

            mutations = [
                (root.replace('w:anchor="map"', 'w:anchor="missing"') + update + overview,
                 "actual bookmark"),
                (root.replace('w:anchor="map"', 'w:anchor="note"') + update + overview,
                 "Heading1 bookmark"),
                (root.replace(MAP, "Other") + update + overview, "Word navigation targets"),
                (root.replace(links, "") + page(3, "send", UPDATE, links, section) + overview,
                 "Word navigation targets"),
                (root + overview + update, "page headings"),
                (root + update + overview.replace(MAP, "Wrong heading"), "page headings"),
                (pages.replace('w:name="map"', 'w:name="send"'), "duplicate Word bookmark name"),
                (pages.replace('w:id="5"', 'w:id="3"'), "duplicate Word bookmark ID"),
                (pages.replace('<w:bookmarkEnd w:id="5"/>', ''), "unclosed Word bookmark"),
                (pages.replace('bookmarkEnd w:id="3"', 'bookmarkEnd w:id="9"'), "mismatched"),
            ]
            if section:
                mutations.append((pages.replace('w:name="send"/>', 'w:name="send"/><w:p/>'),
                                  "unique native heading bookmark"))
            for index, (changed, reason) in enumerate(mutations):
                with self.subTest(section=section, mutation=index, reason=reason):
                    self.assertNotEqual(changed, pages)
                    with self.assertRaisesRegex(AssertionError, reason):
                        check(changed)
