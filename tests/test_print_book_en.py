"""Checks for the English print pipeline that do not touch the Chinese build."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import build_print_book_en as book
from scripts import print_diagrams_en as charts


class EnglishBookTest(unittest.TestCase):
    def test_english_paths_and_manuscript(self):
        self.assertEqual(book.OUT.name, "Cyberpunk-2077-Chronicles-EN.pdf")
        self.assertEqual(book.CHAPTERS.name, "chapters-en")
        chapters = sorted(book.CHAPTERS.glob("*.md"))
        volumes = [book.read_volume(p) for p in chapters]
        self.assertEqual(len(volumes), 10)
        self.assertEqual(sum(len(v[4]) for v in volumes), 76)
        self.assertEqual(volumes[-1][3][2], "A.0")
        for _, _, _, front, _, lines in volumes:
            self.assertNotIn(front[0], "\n".join(lines))

    def test_inline_content_and_navigation(self):
        self.assertIn('#box("€$40,000")', book.inline("Pay `€$40,000`."))
        self.assertIn('#crossref("sec-A.4")', book.inline("[Updates](./10-test.md#a4-updates)"))
        self.assertIn('#crossref("vol-02")', book.inline("[Story](./02-test.md)"))
        self.assertIn('#badge("THEORY")', book.inline("[COMMUNITY THEORY]"))
        self.assertIn('#strong[#emph[', book.inline("***Twilight***"))
        self.assertIn('#footnote[', book.prose("An account (*Deep Space*, pp. 9–10)."))

    def test_grouping_retains_all_columns_and_glossary_languages(self):
        headings = ["War", "Dates", "Parties", "Cause", "Actions", "Result"]
        cells = ["cell-" + str(i) for i in range(6)]
        output = book.records(1, 1, [headings, ["---"] * 6, cells])
        for cell in headings + cells:
            self.assertEqual(output.count(cell), 1)
        glossary = book.records(10, 6, [
            ["No.", "English", "Simplified Chinese", "Meaning"], ["---"] * 4,
            ["29", "Night City", "夜之城", "City on Morro Bay."],
        ])
        self.assertIn("Night City", glossary)
        self.assertIn("夜之城", glossary)

    @unittest.skipUnless(Path(charts.FONT).exists(), "Requires the macOS print fonts")
    def test_all_diagrams_have_a_print_layout(self):
        with TemporaryDirectory() as temp:
            diagrams = charts.render_diagrams(sorted(book.CHAPTERS.glob("*.md")), Path(temp))
            self.assertEqual(len(diagrams), 18)
            self.assertEqual(len(diagrams[15]), 2)
            self.assertTrue(all(p.stat().st_size > 0 for group in diagrams for p in group))
