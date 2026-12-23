import unittest

from scripts.build_print_book import format_inline_typst, render_body_to_typst


class PrintBookTest(unittest.TestCase):
    def render(self, text):
        return render_body_to_typst(
            "10-appendix-transmedia-and-glossary.md",
            text.splitlines(), {}, True, {"num": 0, "sec_count": 0}, {},
        )

    def test_nested_italics_end_with_bold_in_table(self):
        source = "**《裂头蚴》= *Tapeworm***；**《插管》= *Chippin' In***"
        expected = "《裂头蚴》= #emph[Tapeworm]；《插管》= #emph[Chippin' In]"
        self.assertEqual(format_inline_typst(source, bold_mode="none"), expected)
        self.assertEqual(format_inline_typst("***Cyberpunk RED* 公开短年表**"),
                         "#emph[Cyberpunk RED] 公开短年表")

    def test_plain_headings_keep_evidence_labels(self):
        doc = self.render("### 【社区主流考据推论】\n### （*Project Orion*）\n#### `HKGN 102.0 FM`")
        self.assertIn('#sec-h3("【社区主流考据推论】")', doc)
        self.assertIn('#sec-h3("（Project Orion）")', doc)
        self.assertIn('#sec-h4("HKGN 102.0 FM")', doc)

    def test_compound_dossier_labels_keep_both_bracket_pairs(self):
        title = "【官方正史/游戏实证】与【社区主流考据推论】"
        self.assertIn(f'"{title}"', self.render(f"> **{title}**：说明"))

    def test_heading_keeps_short_lead_with_early_footnote(self):
        doc = self.render("开篇。\n\n### 神经接口\n\n红潮时期（据《Cyberpunk RED》），接入网络需要接口。")
        self.assertIn("#block(width: 100%, breakable: false)[红潮时期#footnote[", doc)

    def test_orion_table_stays_with_text_but_not_lexicon(self):
        doc = self.render(
            "### A.4.2 续作企划\n\n说明\n\n"
            "| 议题 | 考据 |\n| --- | --- |\n| 年份 | 未公布 |\n\n"
            "## A.5 术语辞典"
        )
        section, lexicon = doc.split("#lexicon-section")
        self.assertTrue(section.startswith("#block(width: 100%, breakable: false)["))
        self.assertIn("#booktabs-table", section)
        self.assertTrue(section.rstrip().endswith(")\n]"))
        self.assertIn("A.5 术语辞典", lexicon)
