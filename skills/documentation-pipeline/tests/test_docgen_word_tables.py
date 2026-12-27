"""Check editable Word tables and header declarations, independent of pagination."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile


DOCGEN = Path(__file__).resolve().parents[1] / "scripts" / "docgen.py"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ROUTES = ("Fern Loop", "Cedar Ridge", "Lake Path", "Pine Hill")
ACTIONS = ("Inspect", "Clear", "Repaint", "Replace")
TITLE = "Juniper Valley trail survey"
SUMMARY = "The field team checked 64 markers across four routes."
COLUMNS = ["Marker", "Route", "Action"]


def section(index, route):
    rows = [[f"{16 * index + number:03}", route, ACTIONS[number % 4]]
            for number in range(1, 17)]
    return {
        "heading": route,
        "blocks": [
            {"type": "text", "text": f"Check the markers on {route} before the next walk."},
            {"type": "table", "columns": COLUMNS, "rows": rows},
        ],
    }


SECTIONS = [section(i, route) for i, route in enumerate(ROUTES)]
MODEL = {
    "profileVersion": "documentation/v1",
    "audience": "Fictional trail crews",
    "readerTasks": ["Check the next action for each marker."],
    "pages": [{"id": "survey", "title": TITLE, "summary": SUMMARY, "sections": SECTIONS}],
}


def text(element):
    return "".join(node.text or "" for node in element.iter(W + "t"))


@unittest.skipUnless(shutil.which("pandoc"), "Pandoc is required for integration exports")
class WordTableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "report.json"
            source.write_text(json.dumps(MODEL), encoding="utf-8")
            output = Path(directory) / "output"
            subprocess.run(
                [sys.executable, "-B", str(DOCGEN), "build", str(source),
                 "--format", "docx", "--out", str(output)],
                check=True,
            )
            with ZipFile(output / "publication.docx") as publication:
                cls.xml = publication.read("word/document.xml")

    def setUp(self):
        self.body = ET.fromstring(self.xml).find(W + "body")
        self.tables = self.body.findall(W + "tbl")

    def assert_report(self):
        # Check the order of native headings, prose and tables together.
        blocks = []
        for element in self.body:
            if element.tag == W + "tbl":
                blocks.append(("table", ""))
            elif element.tag == W + "p" and text(element):
                style = element.find(W + "pPr/" + W + "pStyle")
                name = style.get(W + "val", "") if style is not None else ""
                blocks.append((name if name.startswith("Heading") else "text", text(element)))
        expected = [("Heading1", TITLE), ("text", SUMMARY)]
        for item in SECTIONS:
            expected.extend([("Heading2", item["heading"]), ("text", item["blocks"][0]["text"]),
                             ("table", "")])
        self.assertEqual(blocks, expected, "native heading and table order")

        for table, item in zip(self.tables, SECTIONS):
            route = item["heading"]
            rows = table.findall(W + "tr")
            data = item["blocks"][1]
            expected_rows = [data["columns"], *data["rows"]]
            self.assertEqual(len(rows), len(expected_rows), f"{route} row count")
            for number, (row, values) in enumerate(zip(rows, expected_rows)):
                label = f"{route} row {number}"
                cells = [text(cell) for cell in row.findall(W + "tc")]
                self.assertEqual(cells, values, f"{label} cells")
                markers = row.findall(W + "trPr/" + W + "tblHeader")
                # An empty on/off element means true. A body row can also
                # explicitly opt out instead of omitting the property.
                flags = [m.get(W + "val", "true") for m in markers]
                allowed = (["1"], ["true"], ["on"]) if number == 0 else (
                    [], ["0"], ["false"], ["off"]
                )
                self.assertIn(flags, allowed, f"{label} repeating header")

    def test_word_tables(self):
        self.assert_report()

    def assert_damage_detected(self, reason):
        # A native table and these literal strings survive every mutation.
        self.assertIsNotNone(self.body.find(W + "tbl"))
        for value in (TITLE, "Cedar Ridge", "Marker", "064"):
            self.assertIn(value, text(self.body))
        with self.assertRaisesRegex(AssertionError, reason):
            self.assert_report()

    def test_missing_header_marker(self):
        properties = self.tables[1].find(W + "tr/" + W + "trPr")
        properties.remove(properties.find(W + "tblHeader"))
        self.assert_damage_detected("Cedar Ridge row 0 repeating header")

    def test_disabled_header_marker(self):
        marker = self.tables[3].find(W + "tr/" + W + "trPr/" + W + "tblHeader")
        marker.set(W + "val", "off")
        self.assert_damage_detected("Pine Hill row 0 repeating header")

    def test_wrong_column_heading(self):
        header = self.tables[2].find(W + "tr")
        header.findall(W + "tc")[1].find(".//" + W + "t").text = "Region"
        self.assert_damage_detected("Lake Path row 0 cells")

    def test_heading_downgraded_to_prose(self):
        title = self.body.find(W + "p/" + W + "pPr/" + W + "pStyle")
        title.set(W + "val", "Normal")
        self.assert_damage_detected("native heading and table order")

    def test_deleted_row(self):
        table = self.tables[2]
        table.remove(table.findall(W + "tr")[8])
        self.assert_damage_detected("Lake Path row count")

    def test_interchanged_rows(self):
        table = self.tables[3]
        rows = table.findall(W + "tr")
        position = list(table).index(rows[13])
        table.remove(rows[14])
        table.insert(position, rows[14])
        self.assert_damage_detected("Pine Hill row 13 cells")

    def test_interchanged_cells(self):
        row = self.tables[0].findall(W + "tr")[9]
        first, second, _ = row.findall(W + "tc")
        row.remove(second)
        row.insert(list(row).index(first), second)
        self.assert_damage_detected("Fern Loop row 9 cells")
