import unittest

from scripts.build_compendium_en import (
    _check_single_mermaid,
    check_anti_myth_and_placeholders,
    check_cjk_and_brackets,
    check_table_parity,
    check_internal_links,
    rewrite_chapter_for_compendium,
    slugify_heading,
)


class CompendiumEnTest(unittest.TestCase):
    def test_slugify_heading(self):
        self.assertEqual(
            slugify_heading("Volume I: Centennial Rise & Fall — 1980s–2077"),
            "volume-i-centennial-rise--fall--1980s2077",
        )
        self.assertEqual(slugify_heading("A.5 Bilingual *Glossary*"), "a5-bilingual-glossary")
        self.assertEqual(slugify_heading("Relic 1.0 / 2.0"), "relic-10--20")
        self.assertEqual(slugify_heading("9.9 Core References & Cross-Volume Links"),
                         "99-core-references--cross-volume-links")

    def test_internal_links_include_cross_references_and_duplicate_titles(self):
        sample = ("# Book\n## Stars & Stripes\n## Notes\n## Notes\n"
                  "[TOC](#stars--stripes)\n[More](#notes-1)\n"
                  "```mermaid\nA[Ignore](#inside-code)\n```\n")
        self.assertEqual(check_internal_links(sample), [])
        self.assertEqual(len(check_internal_links(sample.replace("--", "-"))), 1)
        self.assertEqual(len(check_internal_links(sample + "[More](#missing)")), 1)

    def test_member_section_survives_merging_into_one_book(self):
        text = ("[Appendix A](./10.md) and [A.4](./10.md#a4-game-updates)\n"
                "![Map](../assets/images/map.png)")
        merged = rewrite_chapter_for_compendium(text, {"10.md": "appendix-a"})
        self.assertEqual(
            merged,
            "[Appendix A](#appendix-a) and [A.4](#a4-game-updates)\n"
            "![Map](./assets/images/map.png)",
        )

    def test_table_parity_requires_matching_ending_routes(self):
        zh = "| 路线 | 条件 |\n| --- | --- |\n| 甲 | 1 |\n| 乙 | 2 |"
        en = "| Ending or Route | Details |\n| --- | --- |\n| A | 1 |\n| B | 2 |"
        split = f"### Table 2-2a\n\n{en}\n\n### Table 2-2b\n\n{en}"
        volume = "02-main-narratives-and-mysteries.md"
        self.assertEqual(check_table_parity(volume, split, zh), [])
        self.assertTrue(check_table_parity(volume, split[:-8], zh))
        self.assertTrue(check_table_parity(volume, split.replace("| A |", "| B |", 1), zh))
        self.assertTrue(check_table_parity(volume, split.replace("2-2b", "Other"), zh))
        self.assertTrue(check_table_parity("01.md", split, zh))
        self.assertTrue(check_table_parity("01.md", en, zh + "\n| 丙 | 3 |"))
        self.assertTrue(check_table_parity("01.md", en.replace("---", "abc"), zh))

    def test_cjk_leak_blocked_in_vol1_but_allowed_in_a5(self):
        self.assertTrue(check_cjk_and_brackets("01-era-and-chronology.md", "Night City 夜之城"))
        self.assertTrue(check_cjk_and_brackets("02-main-narratives-and-mysteries.md", "[CANON] 【推论】"))
        a5_sample = (
            "## A.5 Bilingual Glossary\n"
            "| 1 | Arasaka | 荒坂 | Japanese megacorporation |\n"
            "## A.6 References\n"
            "Clean English text only.\n"
        )
        self.assertEqual(check_cjk_and_brackets("10-appendix-transmedia-and-glossary.md", a5_sample), [])
        leaked_a6 = a5_sample + "Stray 中文 in A.6\n"
        self.assertTrue(check_cjk_and_brackets("10-appendix-transmedia-and-glossary.md", leaked_a6))

    def test_mermaid_checks_special_chars_html_and_cjk(self):
        errs = []
        _check_single_mermaid("01.md", 1, ['flowchart LR', 'A["Safe (OK): 2077"] --> B[Bad(Paren)]'], errs)
        self.assertEqual(len(errs), 1)
        errs_html = []
        _check_single_mermaid("01.md", 1, ['flowchart LR', 'A["Line1<br/>Line2"]'], errs_html)
        self.assertEqual(len(errs_html), 1)
        errs_cjk = []
        _check_single_mermaid("01.md", 1, ['flowchart LR', 'A["中文"]'], errs_cjk)
        self.assertEqual(len(errs_cjk), 1)

    def test_anti_myth_and_redundant_parens(self):
        self.assertTrue(check_anti_myth_and_placeholders("01.md", "Rache and Spider Murphy triggered DataKrash."))
        self.assertEqual(check_anti_myth_and_placeholders(
            "01.md", "Rache Bartmoss caused the DataKrash. Spider Murphy was at the tower."), [])
        self.assertTrue(check_anti_myth_and_placeholders(
            "01.md", "They were separate people. Spider Murphy caused the DataKrash."))
        self.assertEqual(
            check_anti_myth_and_placeholders("01.md", "Do not confuse Spider Murphy with Rache Bartmoss's DataKrash."),
            [],
        )
        self.assertTrue(check_anti_myth_and_placeholders("04.md", "Night City (Night City) is a free city."))
        self.assertTrue(check_anti_myth_and_placeholders("05.md", "Patch 2.4 added new vehicles."))
        self.assertEqual(
            check_anti_myth_and_placeholders("10.md", "There is no official Update 2.4."),
            [],
        )
