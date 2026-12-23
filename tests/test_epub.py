import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_epub  # noqa: E402


class TestEpubBuilder(unittest.TestCase):
    def test_inline_formatting_and_internal_links(self):
        file_map = {
            "02-main-narratives-and-mysteries.md": "vol-02.xhtml",
            "10-appendix-transmedia-and-glossary.md": "vol-10.xhtml",
        }
        zh_html = build_epub.format_inline_xhtml(
            "详见**[卷二](./02-main-narratives-and-mysteries.md)**与【官方正史/游戏实证】。",
            "zh-CN",
            file_map,
        )
        self.assertIn('href="vol-02.xhtml"', zh_html)
        self.assertIn('class="badge badge-canon"', zh_html)

        en_html = build_epub.format_inline_xhtml(
            "See [Appendix A.4](./10-appendix-transmedia-and-glossary.md#a4-game-updates-and-the-sequel) and [COMMUNITY THEORY].",
            "en",
            file_map,
        )
        self.assertIn('href="vol-10.xhtml#a4-game-updates-and-the-sequel"', en_html)
        self.assertIn('class="badge badge-theory"', en_html)

        # Nested bold + trailing italic must never leak raw asterisks
        nested = build_epub.format_inline_xhtml(
            "**《裂头蚴》** = *Tapeworm*；**《测试 *Nested***》；***Pure Bold Italic***",
            "zh-CN",
            file_map,
        )
        self.assertNotIn("*", nested)
        self.assertIn("<strong>《裂头蚴》</strong>", nested)
        self.assertIn("<em>Tapeworm</em>", nested)
        self.assertIn("<strong><em>Pure Bold Italic</em></strong>", nested)

    def test_blockquote_embedded_lists(self):
        bq_html = build_epub.render_blockquote_xhtml(
            ["标题行", "- 第一项", "- 第二项", "", "1. 纠偏一", "2. 纠偏二"],
            "zh-CN",
            {},
        )
        self.assertIn("<ul>", bq_html)
        self.assertIn("<ol>", bq_html)
        self.assertIn("<li>第一项</li>", bq_html)
        self.assertIn("<li>纠偏一</li>", bq_html)

    def test_card_head_stays_together_while_long_cards_can_split(self):
        for selector, inside in ((".record-head", "avoid"), (".record-card.long", "auto")):
            with self.subTest(selector=selector):
                rule = re.search(r"(?m)^" + re.escape(selector) + r"\s*\{([^}]*)\}", build_epub.BOOK_CSS)
                self.assertIsNotNone(rule)
                properties = dict(re.findall(r"([\w-]+)\s*:\s*([^;]+);", rule.group(1)))
                for prefix in ("page-break-", "break-"):
                    self.assertEqual(properties.get(prefix + "inside"), inside)
                    if selector == ".record-head":
                        self.assertEqual(properties.get(prefix + "after"), "avoid")

    def test_build_and_validate_both_editions(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            zh_out = tmp_dir / "zh.epub"
            en_out = tmp_dir / "en.epub"

            zh_info = build_epub.build_edition("zh", zh_out)
            en_info = build_epub.build_edition("en", en_out)

            # Asset & table parity
            self.assertEqual(zh_info["images"], 60)
            self.assertEqual(zh_info["tables"], 56)
            self.assertEqual(zh_info["mermaids"], 18)
            self.assertEqual(zh_info["diagrams"], 19)
            self.assertEqual(zh_info["lexicon_tables"], 6)  # 5 in A.5 + 1 in Vol 8 slang

            self.assertEqual(en_info["images"], 60)
            self.assertEqual(en_info["tables"], 57)
            self.assertEqual(en_info["mermaids"], 18)
            self.assertEqual(en_info["diagrams"], 19)
            self.assertEqual(en_info["lexicon_tables"], 6)  # 5 in A.5 + 1 in Vol 8 slang

            build_epub.validate_epub(zh_out)
            build_epub.validate_epub(en_out)

            for lang, epub_path in (("zh", zh_out), ("en", en_out)):
                with zipfile.ZipFile(epub_path) as zf:
                    names = zf.namelist()
                    svgs = [n for n in names if n.startswith("OEBPS/diagrams/") and n.endswith(".svg")]
                    self.assertEqual(len(svgs), 19, f"{lang}: expected 19 SVG diagrams")

                    all_xhtml = "\n".join(
                        zf.read(n).decode("utf-8") for n in names if n.endswith(".xhtml")
                    )
                    # Zero raw Mermaid fallback blocks and zero leaked bold/italic markers
                    self.assertIsNone(
                        re.search(r"<pre[^>]*>.*?(?:flowchart|graph\s+TD|graph\s+LR)", all_xhtml, re.S)
                    )
                    self.assertEqual(
                        re.findall(r"(?:\*\*\*|\*\*)[^<\n]{1,40}(?:\*\*\*|\*\*)", all_xhtml),
                        [],
                    )

                    # Vol 8 slang table renders as semantic <dl class="lex-list">
                    v8 = zf.read("OEBPS/vol-08.xhtml").decode("utf-8")
                    self.assertIn('<dl class="lex-list">', v8)

                    # nav.xhtml and toc.ncx have exact 92-entry pre-order parity
                    ncx = ET.fromstring(zf.read("OEBPS/toc.ncx"))
                    play_orders = [
                        int(el.attrib["playOrder"])
                        for el in ncx.iter()
                        if el.tag.endswith("}navPoint")
                    ]
                    self.assertEqual(len(play_orders), 92)
                    self.assertEqual(play_orders, list(range(1, 93)))

                    if lang == "zh":
                        v2 = zf.read("OEBPS/vol-02.xhtml").decode("utf-8")
                        self.assertIn('<ol start="4">', v2)
                        self.assertIn("实证记录（《赛博朋克 2020》与游戏主线）</h3>", v2)

                        # R2 §1.2: Diagram 03 Chinese SVG must never split arrow chains into overlapping <text> nodes
                        d3_svg = ET.fromstring(zf.read("OEBPS/diagrams/diagram-zh-03-1.svg"))
                        text_els = [el for el in d3_svg.iter() if el.tag.split("}")[-1] == "text"]
                        self.assertTrue(any("《狗咬狗》" in "".join(el.itertext()) for el in text_els))
                        for el in text_els:
                            full_txt = "".join(el.itertext())
                            if "《狗咬狗》" in full_txt:
                                self.assertIn("救迈尔斯", full_txt)
                        # No standalone Menlo arrow <text> elements in CJK SVGs
                        self.assertFalse(
                            any(el.attrib.get("font-family") == "Menlo" for el in text_els)
                        )

                        # R2 §2.3 & §2.4: Diagram 07 members & Diagram 03 route disambiguation (ZH)
                        v5 = zf.read("OEBPS/vol-05.xhtml").decode("utf-8")
                        for member in ("网监", "创伤小组", "暴恐机动队"):
                            self.assertIn(member, v5)
                        self.assertIn("圣杯国王路线", v2)
                        self.assertIn("星币国王路线", v2)
                    else:
                        # R2 §2.1: EN Vol 7 §7.1.2 all 10 cyberware cards preserve Category title & Slots field
                        v7 = zf.read("OEBPS/vol-07.xhtml").decode("utf-8")
                        self.assertEqual(v7.count('<span class="field-label">Slots</span>'), 10)
                        self.assertNotIn("OPERATING SYSTEM</span>1", v7)
                        self.assertNotIn("FRONTAL CORTEX</span>3", v7)

                        # R2 §2.2: EN Appendix A.2 preserves both official anime links
                        v10 = zf.read("OEBPS/vol-10.xhtml").decode("utf-8")
                        self.assertIn(
                            "https://www.cyberpunk.net/en/news/35512/announcing-an-original-anime-series-cyberpunk-edgerunners",
                            v10,
                        )
                        self.assertIn("https://www.cyberpunk.net/en/edgerunners2", v10)

                        # R2 §2.3 & §2.4: Diagram 07 members & Diagram 03 route disambiguation (EN)
                        v5 = zf.read("OEBPS/vol-05.xhtml").decode("utf-8")
                        for member in ("NetWatch", "Trauma Team", "MaxTac"):
                            self.assertIn(member, v5)
                        v2 = zf.read("OEBPS/vol-02.xhtml").decode("utf-8")
                        self.assertIn("King of Cups route", v2)
                        self.assertIn("King of Pentacles route", v2)

                    # R2 §1.1: Every <figure> across all XHTML files has <figcaption> first/last and no <details> child
                    for name in names:
                        if name.startswith("OEBPS/") and name.endswith(".xhtml"):
                            doc = ET.fromstring(zf.read(name))
                            for fig in doc.iter():
                                if fig.tag.split("}")[-1] == "figure":
                                    child_tags = [c.tag.split("}")[-1] for c in fig]
                                    self.assertNotIn("details", child_tags, f"{lang} {name}: <details> inside <figure>")
                                    if "figcaption" in child_tags:
                                        self.assertEqual(child_tags.count("figcaption"), 1)
                                        self.assertTrue(
                                            child_tags[0] == "figcaption" or child_tags[-1] == "figcaption",
                                            f"{lang} {name}: <figcaption> not first/last in <figure>",
                                        )

                    # R2 §2.2: All external URLs from every Markdown chapter survive as live <a href> targets
                    ch_dir = ROOT / ("chapters" if lang == "zh" else "chapters-en")
                    for md_file in sorted(ch_dir.glob("*.md")):
                        md_urls = set(re.findall(r"\]\((https?://[^)]+)\)", md_file.read_text(encoding="utf-8")))
                        vol_num = md_file.name.split("-")[0]
                        doc = ET.fromstring(zf.read(f"OEBPS/vol-{vol_num}.xhtml"))
                        xhtml_hrefs = {
                            el.attrib["href"]
                            for el in doc.iter()
                            if el.tag.split("}")[-1] == "a" and "href" in el.attrib
                        }
                        for url in md_urls:
                            self.assertIn(url, xhtml_hrefs, f"{lang} {md_file.name}: lost URL {url}")

            # CLI --verify mode succeeds without rebuilding
            res = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts" / "build_epub.py"), "--verify", str(zh_out)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("OK", res.stdout)


if __name__ == "__main__":
    unittest.main()
