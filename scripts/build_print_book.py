#!/usr/bin/env python3
"""Semantic Markdown -> Typst print-book compiler for 《赛博朋克2077编年史》.

Produces an international B5/16mo hardcover-grade PDF (185×260mm) optimized for screen reading:
- Cover B (Swiss Archival Hardcover, no "典藏版")
- Half-Title (i), Colophon (ii), Editorial Note (iii), Real-Page-Number TOC (iv+)
- 4 Full-Bleed Obsidian Part Dividers (zero blank parity pages)
- 10 Volume Openers (Full-Bleed Frontispiece + Symmetric Chapter Drop with Era Badge & Coord Strip)
- Symmetric 141mm full-width column (left/right 22mm, 10.5pt 五号字) + native page-bottom footnotes
- Modern no-indent paragraphs with spacing, 3-line Drop Caps, 〔考〕/〔推〕 print stamps
- Archival Dossier insets (replacing blockquotes), hanging-indent lists, breakable Booktabs 3-line tables
- 3x high-DPI print-ink Mermaid infographics & Two-Column Print Lexicon (Appendix A.5)
- Minimalist dark Back Cover with offline-generated scannable QR code
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image

PROJECT_DIR = Path(__file__).resolve().parent.parent
CHAPTERS_DIR = PROJECT_DIR / "chapters"
IMAGES_DIR = PROJECT_DIR / "assets" / "images"
TEMPLATE_PATH = PROJECT_DIR / "scripts" / "book_template.typ"
OUTPUT_PDF = PROJECT_DIR / "Cyberpunk-2077-Chronicles.pdf"

BUILD_DIR = Path(tempfile.gettempdir()) / "cp2077-typst-build"
JPG_CACHE_DIR = BUILD_DIR / "images"
DIAG_DIR = BUILD_DIR / "diagrams"
QR_PNG_PATH = BUILD_DIR / "repo-qr.png"
BOOK_TYP_PATH = BUILD_DIR / "book.typ"

REPO_URL = "https://github.com/windsor8890/cyberpunk-2077-chronicles"

PARTS_CONFIG = [
    {
        "roman": "I",
        "en_label": "PART I // CHRONICLES",
        "cn_title": "上编 · 纪年本纪",
        "era_range": "1980s — 2077（附 2078–2079）",
        "epigraph": "未来从未在一夜之间腐烂；它只是在人们默许每一次并购、签下每一纸法案、将灵魂折算成信用点的漫长百年里，一步步走向了霓虹映照的废墟。",
        "files": [
            ("01-era-and-chronology.md", "01", "卷　一", "PART I · 上编 纪年本纪", "上编 · 卷一　百年兴衰本纪", "1980s–2077", "vol-01",
             "四人帮与大崩溃、建城与暗杀、四次公司战争、数据崩溃、2023 核爆双版本真相、红潮与统一战争。"),
            ("02-main-narratives-and-mysteries.md", "02", "卷　二", "PART I · 上编 纪年本纪", "上编 · 卷二　黑墙黄昏本纪", "2077 / 2079", "vol-02",
             "本体与《往日之影》双分叉脉络、全结局与塔罗隐喻、CN-07、蓝眼睛先生、黑墙裂痕与 FF:06:B5。"),
        ],
    },
    {
        "roman": "II",
        "en_label": "PART II // TREATISES OF 2077",
        "cn_title": "中编 · 2077 断代书志",
        "era_range": "2077 CROSS-SECTION",
        "epigraph": "时间纵轴之外，更需一幅横断面解剖图：自近地轨道至恶土公路，从财阀董事局到义体手术椅，拆解 2077 年黑暗未来的全部齿轮。",
        "files": [
            ("03-global-geopolitics-and-orbit.md", "03", "卷　三", "PART II · 中编 2077 断代书志", "中编 · 卷三　地缘与轨道志", "2077 全球", "vol-03",
             "新美国与自由州、欧共体与新苏联、东亚与非洲航天枢纽、高轨人与水晶宫殖民地。"),
            ("04-night-city-geography.md", "04", "卷　四", "PART II · 中编 2077 断代书志", "中编 · 卷四　夜之城地理志", "2077 空间", "vol-04",
             "自由市宪章、六大行政区与子分区、狗镇飞地、恶土腹地、巨型建筑与太空港。"),
            ("05-megacorporations-and-institutions.md", "05", "卷　五", "PART II · 中编 2077 断代书志", "中编 · 卷五　巨企与公权志", "2077 制度", "vol-05",
             "荒坂三派系、军科与新美国旋转门、康陶/生物技术/夜氏、创伤小组、网监与 FIA。"),
            ("06-gangs-nomads-and-underworld.md", "06", "卷　六", "PART II · 中编 2077 断代书志", "中编 · 卷六　帮派与恶土志", "2077 暗面", "vol-06",
             "九大帮派、狗镇幽冥犬、流浪者七大国、十大职业、中间人与夜之城监狱。"),
            ("07-technology-cyberware-and-net.md", "07", "卷　七", "PART II · 中编 2077 断代书志", "中编 · 卷七　科技与黑墙志", "1990s–2077", "vol-07",
             "义体与 FBC、赛博精神病、旧网崩溃与黑墙、塞诺苏尔、灵魂杀手、神舆与超梦。"),
            ("08-society-economy-and-culture.md", "08", "卷　八", "PART II · 中编 2077 断代书志", "中编 · 卷八　社会与美学志", "2077 民生", "vol-08",
             "寿命鸿沟与欧元经济、禽类灭绝与 SCOP、四大美学、传媒电台、宗教与俚语。"),
        ],
    },
    {
        "roman": "III",
        "en_label": "PART III // BIOGRAPHIES",
        "cn_title": "下编 · 人物列传",
        "era_range": "1919 — 2079",
        "epigraph": "霓虹与混凝土不过是夜之城的骨架；真正驱动它厮杀与吞噬的，是董事会里的血缘密谋、旧网深处的数字幽灵，以及无数燃烧殆尽的街头执念。",
        "files": [
            ("09-key-figures-and-factions.md", "09", "卷　九", "PART III · 下编 人物列传", "下编 · 卷九　群雄列传", "1919–2079", "vol-09",
             "荒坂皇族、2020s 传奇、2077 主角团、《往日之影》群像、《边缘行者》双季与幕后阴影。"),
        ],
    },
    {
        "roman": "A",
        "en_label": "APPENDIX // TRANSMEDIA CANON",
        "cn_title": "附录 · 跨媒介档案",
        "era_range": "1988 — 2026.12",
        "epigraph": "戏里百年史诗，戏外四十年铅字与代码。此处收敛桌游演进、动画双季、补丁年表、双栏术语辞典与文献总目。",
        "files": [
            ("10-appendix-transmedia-and-glossary.md", "A", "附　录", "APPENDIX · 跨媒介正史档案", "附录 · 跨媒介正史档案", "1988–2026", "vol-10",
             "桌游演进、动画双季、设定集小说漫画、游戏 1.6–2.51、双栏双语辞典与索引。"),
        ],
    },
]

FILE_TO_LABEL = {
    entry[0]: entry[6]
    for p in PARTS_CONFIG
    for entry in p["files"]
}

STAMP_REPLACEMENTS = [
    ("【官方正史/游戏实证（终版定案）】", "#(mk-canon)"),
    ("【官方正史/游戏实证】", "#(mk-canon)"),
    ("【官方正史】", "#(mk-canon)"),
    ("【官方实证】", "#(mk-canon)"),
    ("【社区主流考据推论】", "#(mk-theory)"),
    ("【社区推论】", "#(mk-theory)"),
    ("【待核实/官方未公开】", "#(mk-open)"),
    ("【官方未公开/待核实】", "#(mk-open)"),
    ("【待核实】", "#(mk-open)"),
    ("【官方宣发冲突记录】", "#(mk-alt)"),
    ("【关键版本反转】", "#(mk-canon)"),
]

# Source parentheticals suitable to elevate into page-bottom footnotes
SIDENOTE_TRIGGER_RE = re.compile(
    r"（((?:据|出自|见|参见|详见|详参|注：|注:)[^（）]{4,135})）"
)
ENGLISH_SOURCE_PAREN_RE = re.compile(
    r"（(\*?(?:Corporation Report|Cyberpunk 2020|Cyberpunk RED|Firestorm|CEMK|Night Market Index|Chromebook|Interface RED|Deep Space|NeoTribes|CDPR|Patch 2\.|Update 2\.)[^（）]{2,120})）"
)
YEAR_RANGE_RE = re.compile(r"((?:19|20)\d{2}s?[–\-—](?:(?:19|20)\d{2}s?|2077前夜))")


def typ_escape(s: str) -> str:
    """Escape plain text characters that have syntactic meaning in Typst markup."""
    out = []
    n = len(s)
    for idx, ch in enumerate(s):
        if ch in ("\\", "#", "$", "@", "<", ">", "*", "_", "`", "[", "]", "~"):
            out.append("\\" + ch)
        elif ch == "/" and idx + 1 < n and s[idx + 1] in ("/", "*"):
            out.append("\\/")
        else:
            out.append(ch)
    return "".join(out)


def typ_str(s: str) -> str:
    """Quote a Python string safely as a Typst string literal."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def optimize_images() -> int:
    JPG_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for src in sorted(IMAGES_DIR.glob("*.png")):
        count += 1
        dst = JPG_CACHE_DIR / (src.stem + ".jpg")
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime and dst.stat().st_size > 0:
            continue
        with Image.open(src) as im:
            rgb = im.convert("RGB")
            max_w = 1800
            if rgb.width > max_w:
                new_h = round(rgb.height * (max_w / rgb.width))
                rgb = rgb.resize((max_w, new_h), Image.Resampling.LANCZOS)
            rgb.save(dst, format="JPEG", quality=87, optimize=True, subsampling=0)
    return count


def generate_qr_code(url: str, out_path: Path) -> None:
    """Generate a crisp offline scannable QR PNG using macOS CoreImage."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    swift_code = """
import Foundation
import CoreImage
import AppKit

let args = CommandLine.arguments
let urlStr = args[1]
let outPath = args[2]
let data = urlStr.data(using: .utf8)!
let filter = CIFilter(name: "CIQRCodeGenerator")!
filter.setValue(data, forKey: "inputMessage")
filter.setValue("M", forKey: "inputCorrectionLevel")
guard let ciImg = filter.outputImage else { exit(1) }
let scale: CGFloat = 14.0
let scaled = ciImg.transformed(by: CGAffineTransform(scaleX: scale, y: scale))
let ctx = CIContext(options: nil)
guard let cgImg = ctx.createCGImage(scaled, from: scaled.extent) else { exit(1) }
let rep = NSBitmapImageRep(cgImage: cgImg)
guard let png = rep.representation(using: .png, properties: [:]) else { exit(1) }
try png.write(to: URL(fileURLWithPath: outPath))
"""
    subprocess.run(["swift", "-e", swift_code, url, str(out_path)], check=True)
    if not out_path.exists() or out_path.stat().st_size == 0:
        raise RuntimeError("QR code generation failed")


def strip_md_inline_to_plain(s: str, *, keep_stamps: bool = False) -> str:
    """Remove inline formatting. Some headings consist entirely of evidence labels."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = s.replace("*", "").replace("`", "")
    if not keep_stamps:
        for old, _ in STAMP_REPLACEMENTS:
            s = s.replace(old, "")
    return s.strip()


def heading_str(s: str) -> str:
    return typ_str(strip_md_inline_to_plain(s, keep_stamps=True))


_PURE_NUM_DATE_RE = re.compile(
    r"^(?:约|逾|近|至迟|超过|第|共|仅|不足|多达)?\s*[\d\s\-–—年月日号天小时岁万亿千百十%,\.至到/€$eb]+$"
)
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
# At the end of **title *English***, the first closing star belongs to italics.
_BOLD_SPAN_RE = re.compile(r"\*\*([^\n]+?)\*\*(?!\*)")
_LATIN_WORD_RE = re.compile(r"[A-Za-z]{3,}")
_VOL9_PERSON_RE = re.compile(
    r"^(?:V|[\u4e00-\u9fff·•]{2,10})[（(][A-Za-z\u4e00-\u9fff\s\./\-–—\d年月日，,'\"“”]+?[）)]$"
)
_VOL9_SECONDARY_PERSON_RE = re.compile(
    r"^[\u4e00-\u9fff·•]{2,10}[（(][A-Z][A-Za-z\s\.\-'\"“”]+"
)
_INTRO_CUES = (
    "名为", "称为", "称作", "简称", "秘密同盟", "触发", "发动",
    "确立", "构建", "演化为", "即", "——", "标志", "代号", "设立", "颁布",
)
_CLAUSE_LEAD_BAD = (
    "拥有", "仅", "必须", "绝非", "切忌", "一旦", "不仅", "实证",
    "官方", "社区", "游戏记忆", "并非", "不要", "严格",
)


def split_bilingual_bold(inner: str) -> tuple[str, str]:
    """Split trailing parentheticals (English, abbreviations, dates, notes) outside #strong[...]."""
    s = inner.strip()
    if not s:
        return inner, ""

    pairs = {"）": "（", ")": "("}
    cut = len(s)
    while cut > 0 and s[cut - 1] in pairs:
        close_ch = s[cut - 1]
        open_ch = pairs[close_ch]
        depth = 0
        idx = cut - 1
        found = -1
        while idx >= 0:
            ch = s[idx]
            if ch == close_ch:
                depth += 1
            elif ch == open_ch:
                depth -= 1
                if depth == 0:
                    found = idx
                    break
            idx -= 1
        if found <= 0:
            break
        # Do not leave trailing whitespace inside bold head
        prefix = s[:found].rstrip()
        if not prefix:
            break
        cut = len(prefix)
        # Skip optional whitespace immediately before another adjacent trailing paren
        while cut > 0 and s[cut - 1].isspace():
            cut -= 1

    if cut == len(s):
        return inner, ""
    head = inner[:cut]
    tail = inner[cut:]
    if not head.strip():
        return inner, ""
    return head, tail


def _norm_term(s: str) -> str:
    return re.sub(r"[\s“”\"'‘’《》「」『』（）()·•\-\u0000]", "", s).lower()


def _select_bold_keeps(
    work: str,
    matches: list[re.Match[str]],
    bold_mode: str,
    bold_ctx: dict[str, Any] | None,
) -> dict[int, tuple[str, str]]:
    """Return {match_idx: (bold_head, plain_tail)} for strong spans worth keeping."""
    if not matches or bold_mode == "none":
        return {}

    ctx = bold_ctx or {"seen_vol": set(), "seen_book": set(), "is_vol9": False}
    is_vol9 = bool(ctx.get("is_vol9", False))
    seen_vol: set[str] = ctx.setdefault("seen_vol", set())
    seen_book: set[str] = ctx.setdefault("seen_book", set())

    def _split_clean(raw: str) -> tuple[str, str]:
        return split_bilingual_bold(raw)

    # Booktabs table column 0: keep only first lookup name (short, non-numeric, non-sentence)
    if bold_mode == "table_col0":
        raw0 = matches[0].group(1)
        head, tail = _split_clean(raw0)
        head_plain = re.sub(r"\x00S\d+\x00", "", head).strip("“”\"《》 ")
        if (
            head_plain
            and len(head_plain) <= 14
            and not any(p in head_plain for p in ("。", "；", "！", "？"))
            and not _PURE_NUM_DATE_RE.match(head_plain)
            and _CJK_RE.search(head_plain)
        ):
            return {0: (head, tail)}
        return {}

    # List items & Vol 9 biography entries
    if bold_mode == "entry":
        m0 = matches[0]
        after0 = work[m0.end():m0.end() + 4]
        head0, tail0 = _split_clean(m0.group(1))
        # Check if lead-in ends with colon right after `**...**` (or after optional parens before colon)
        has_lead_colon = m0.start() <= 3 and re.match(r"^\s*(?:[（(][^）)\n]{0,60}[）)])?\s*[：:]", work[m0.end():])
        if has_lead_colon:
            head0_plain = re.sub(r"\x00S\d+\x00", "", head0).strip()
            if (
                head0_plain
                and len(head0_plain) <= 22
                and not any(p in head0_plain for p in ("。", "；"))
                and not head0_plain.startswith("【")
            ):
                keeps: dict[int, tuple[str, str]] = {0: (head0, tail0)}
                if is_vol9:
                    sec_kept = 0
                    for idx in range(1, len(matches)):
                        if sec_kept >= 2:
                            break
                        raw_i = matches[idx].group(1)
                        if _VOL9_SECONDARY_PERSON_RE.match(raw_i.strip()):
                            hi, ti = _split_clean(raw_i)
                            if _CJK_RE.search(hi) and len(hi.strip()) <= 10:
                                keeps[idx] = (hi, ti)
                                sec_kept += 1
                return keeps
        # Entries without lead-in `**：` fall back to paragraph scoring

    # Regular narrative paragraph (and Vol 9 multi-person bio paragraphs)
    if is_vol9 and bold_mode == "para":
        person_keeps: dict[int, tuple[str, str]] = {}
        for idx, m in enumerate(matches):
            raw_i = m.group(1).strip()
            if "\x00S" in raw_i:
                continue
            if _VOL9_PERSON_RE.match(raw_i):
                hi, ti = _split_clean(raw_i)
                hi_s = hi.strip()
                if hi_s == "V" or (2 <= len(_CJK_RE.findall(hi_s)) <= 8 and not any(p in hi_s for p in ("。", "，", "；"))):
                    person_keeps[idx] = (hi, ti)
                    if len(person_keeps) >= 3:
                        break
        if person_keeps:
            return person_keeps

    # Detect parallel agency / entity lists: `**A**、**B** 与 **C**`
    parallel_idx: set[int] = set()
    sep_pat = re.compile(r"^\s*[、/与及和或]\s*$")
    for idx in range(len(matches) - 1):
        between = work[matches[idx].end():matches[idx + 1].start()]
        if len(between) <= 6 and sep_pat.match(between):
            parallel_idx.add(idx)
            parallel_idx.add(idx + 1)

    best_idx = -1
    best_score = 0
    best_pair: tuple[str, str] = ("", "")
    best_norm = ""

    for idx, m in enumerate(matches):
        raw_i = m.group(1)
        if not raw_i.strip() or re.fullmatch(r"\x00S\d+\x00", raw_i.strip()):
            continue
        if any(p in raw_i for p in ("。", "！", "？", "；", "：")):
            continue
        # Reject spans right after a stamp sentinel
        left_near = work[max(0, m.start() - 10):m.start()]
        if re.search(r"\x00S\d+\x00\s*$", left_near):
            continue
        head, tail = _split_clean(raw_i)
        # Do not bold leading stamp sentinels
        if head.lstrip().startswith("\x00S"):
            continue
        head_clean = re.sub(r"\x00S\d+\x00", "", head).strip()
        head_inner = head_clean.strip("“”\"'‘’《》 ")
        if not head_inner:
            continue
        if not (is_vol9 and head_inner == "V") and not _CJK_RE.search(head_inner):
            continue
        if _PURE_NUM_DATE_RE.match(head_inner):
            continue
        if len(head_inner) > 14:
            continue

        score = 0
        if _LATIN_WORD_RE.search(tail):
            score += 4
        if (head_clean.startswith("“") and head_clean.endswith("”")) or (
            head_clean.startswith("《") and head_clean.endswith("》")
        ):
            score += 3
        left_ctx = work[max(0, m.start() - 14):m.start()]
        if any(cue in left_ctx for cue in _INTRO_CUES):
            score += 2
        cjk_n = len(_CJK_RE.findall(head_inner))
        if 2 <= cjk_n <= 9:
            score += 1
        if idx in parallel_idx:
            score -= 6
        if any(head_inner.startswith(bad) for bad in _CLAUSE_LEAD_BAD):
            score -= 5
        norm = _norm_term(head_inner)
        if norm in seen_vol:
            score -= 5
        elif norm in seen_book:
            score -= 3

        if score > best_score:
            best_score = score
            best_idx = idx
            best_pair = (head, tail)
            best_norm = norm

    if best_idx >= 0 and best_score >= 1:
        if best_norm:
            seen_vol.add(best_norm)
            seen_book.add(best_norm)
        return {best_idx: best_pair}
    return {}


def format_inline_typst(
    text: str,
    sidenote_state: dict[str, Any] | None = None,
    allow_sidenotes: bool = False,
    sentinels: dict[str, str] | None = None,
    bold_mode: str = "none",
    bold_ctx: dict[str, Any] | None = None,
) -> str:
    """Convert inline Markdown (bold, italic, code, links, canon stamps, footnotes) to Typst.

    A single shared `sentinels` dictionary is passed through every recursive call and expanded
    only at the root invocation, preventing nested placeholder leaks (e.g. raw S0/S1 tokens).
    Semantic bold curation runs strictly at the root invocation according to `bold_mode`.
    """
    is_root = sentinels is None
    if sentinels is None:
        sentinels = {}

    def put_sentinel(typ_expr: str) -> str:
        key = f"\x00S{len(sentinels)}\x00"
        sentinels[key] = typ_expr
        return key

    work = text
    # Replace stamp badges first
    for raw_stamp, typ_call in STAMP_REPLACEMENTS:
        if raw_stamp in work:
            work = work.replace(raw_stamp, put_sentinel(typ_call))

    # Extract eligible source-citation parentheticals into native page-bottom footnotes
    if allow_sidenotes and sidenote_state is not None:
        def sn_repl(m: re.Match[str]) -> str:
            if sidenote_state["sec_count"] >= 5:
                return m.group(0)
            inner = m.group(1).strip()
            # Skip cross-volume navigation pointers that read better inline
            if inner.startswith(("详参附录", "详见卷", "详载卷", "详参卷")) and len(inner) < 20:
                return m.group(0)
            sidenote_state["num"] += 1
            sidenote_state["sec_count"] += 1
            body_typ = format_inline_typst(inner, None, False, sentinels=sentinels, bold_mode="none")
            return put_sentinel(f"#footnote[{body_typ}]")

        work = SIDENOTE_TRIGGER_RE.sub(sn_repl, work)
        work = ENGLISH_SOURCE_PAREN_RE.sub(sn_repl, work)

    # Inline links: [label](url)
    def link_repl(m: re.Match[str]) -> str:
        label_raw = m.group(1)
        url = m.group(2).strip()
        label_typ = format_inline_typst(label_raw, None, False, sentinels=sentinels, bold_mode="none")
        rel_m = re.match(r"^\./([^)#/]+\.md)(?:#.*)?$", url)
        if rel_m and rel_m.group(1) in FILE_TO_LABEL:
            lbl = FILE_TO_LABEL[rel_m.group(1)]
            return put_sentinel(f"#link(<{lbl}>)[{label_typ}]")
        if url.startswith(("http://", "https://")):
            return put_sentinel(f"#link({typ_str(url)})[{label_typ}]")
        return put_sentinel(label_typ)

    work = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_repl, work)

    # Inline code `...`
    def code_repl(m: re.Match[str]) -> str:
        return put_sentinel(f"#raw({typ_str(m.group(1))})")

    work = re.sub(r"`([^`]+)`", code_repl, work)

    # Bold+Italic ***...*** -> keep italic only (avoid uncurated extra bold)
    def bi_repl(m: re.Match[str]) -> str:
        inner = format_inline_typst(m.group(1), None, False, sentinels=sentinels, bold_mode="none")
        return put_sentinel(f"#emph[{inner}]")

    work = re.sub(r"\*\*\*([^*]+?)\*\*\*", bi_repl, work)

    # Bold **...** with context-aware semantic curation strictly at root level
    if is_root:
        b_matches = list(_BOLD_SPAN_RE.finditer(work))
        if b_matches:
            keeps = _select_bold_keeps(work, b_matches, bold_mode, bold_ctx)
            rebuilt: list[str] = []
            cursor = 0
            for idx, m in enumerate(b_matches):
                rebuilt.append(work[cursor:m.start()])
                if idx in keeps:
                    head, tail = keeps[idx]
                    head_typ = format_inline_typst(head, None, False, sentinels=sentinels, bold_mode="none")
                    tail_typ = (
                        format_inline_typst(tail, None, False, sentinels=sentinels, bold_mode="none")
                        if tail
                        else ""
                    )
                    rebuilt.append(put_sentinel(f"#strong[{head_typ}]{tail_typ}"))
                else:
                    inner_typ = format_inline_typst(m.group(1), None, False, sentinels=sentinels, bold_mode="none")
                    rebuilt.append(put_sentinel(inner_typ))
                cursor = m.end()
            rebuilt.append(work[cursor:])
            work = "".join(rebuilt)
    else:
        def b_strip(m: re.Match[str]) -> str:
            inner = format_inline_typst(m.group(1), None, False, sentinels=sentinels, bold_mode="none")
            return put_sentinel(inner)

        for _ in range(3):
            new_work = _BOLD_SPAN_RE.sub(b_strip, work)
            if new_work == work:
                break
            work = new_work

    # Italic *...* (single asterisks not adjacent to whitespace on inside)
    def i_repl(m: re.Match[str]) -> str:
        inner = format_inline_typst(m.group(1), None, False, sentinels=sentinels, bold_mode="none")
        return put_sentinel(f"#emph[{inner}]")

    work = re.sub(r"(?<!\*)\*([^\s*\n](?:[^*\n]*?[^\s*\n])?)\*(?!\*)", i_repl, work)

    # Escape only plain text; preserve sentinel tokens intact for root expansion
    pieces = re.split(r"(\x00S\d+\x00)", work)
    out_parts: list[str] = []
    for piece in pieces:
        if piece in sentinels:
            out_parts.append(piece)
        else:
            out_parts.append(typ_escape(piece))
    result = "".join(out_parts)

    if is_root:
        for _ in range(16):
            if "\x00S" not in result:
                break
            result = re.sub(
                r"\x00S\d+\x00",
                lambda m: sentinels.get(m.group(0), m.group(0)),
                result,
            )
    return result


def split_md_table_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    # Protect escaped pipes
    s = s.replace("\\|", "\x01PIPE\x01")
    cells = [c.strip().replace("\x01PIPE\x01", "|") for c in s.split("|")]
    return cells


def compute_table_cols(headers: list[str], rows: list[list[str]]) -> str:
    n = len(headers)
    if n <= 1:
        return "(1fr,)"
    # Reserve space for unbreakable style names, year pairs and ISBNs.
    if n == 7 and headers[0] == "美学风格":
        return "(23mm, 16mm, 17mm, 1.25fr, 1.1fr, 1fr, 1.1fr)"
    if n == 6 and headers[:2] == ["类型", "年份"] and "ISBN" in headers[4]:
        return "(11mm, 18mm, 1fr, 0.85fr, 37mm, 1.2fr)"
    # Estimate column weight by median/max display length
    weights: list[float] = []
    for ci in range(n):
        lens = [len(strip_md_inline_to_plain(headers[ci]))]
        for r in rows[:20]:
            if ci < len(r):
                lens.append(len(strip_md_inline_to_plain(r[ci])))
        mx = max(lens) if lens else 4
        avg = sum(lens) / len(lens) if lens else 4
        if mx <= 4:
            w = 0.85
        elif mx <= 8:
            w = 1.25
        else:
            w = min(max(avg * 0.13 + mx * 0.035, 1.1), 3.2)
        weights.append(round(w, 2))
    parts = ", ".join(f"{w}fr" for w in weights)
    return f"({parts})"


def parse_chapter_front_and_blocks(md_text: str) -> dict[str, Any]:
    lines = md_text.splitlines()
    title = ""
    subtitle = ""
    epigraph = ""
    coord_note = ""
    body_start = 0

    # Extract H1 title
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("# "):
            raw_h1 = s[2:].strip()
            # Split "卷一：百年兴衰本纪——大崩溃、..." into title + subtitle
            raw_h1 = re.sub(r"^(?:卷[一二三四五六七八九]|附录)[：:]\s*", "", raw_h1)
            if "——" in raw_h1:
                parts = raw_h1.split("——", 1)
                title = parts[0].strip()
                subtitle = parts[1].strip()
            else:
                title = raw_h1.strip()
            i += 1
            break
        i += 1

    # Consume leading epigraph & coord blockquotes before first ## heading
    while i < len(lines):
        s = lines[i].strip()
        if s == "" or s == "---":
            i += 1
            continue
        if s.startswith(">"):
            bq_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                bq_lines.append(lines[i].strip()[1:].strip())
                i += 1
            joined = " ".join(bq_lines).strip()
            if "编年坐标" in joined or "编纂基准" in joined:
                coord_note = re.sub(r"^\*\*(?:编年坐标|编纂基准)\*\*[：:]\s*", "", joined)
            elif not epigraph:
                epigraph = joined.strip("*")
            continue
        break

    body_start = i
    # Collect remaining lines, elevating the FIRST image to the Verso Frontispiece
    front_img = None
    remaining = lines[body_start:]
    img_idx = None
    for k, ln in enumerate(remaining):
        m = re.match(r"^!\[([^\]]*)\]\(\.\./assets/images/([^)]+)\)\s*$", ln.strip())
        if m:
            img_idx = k
            alt = m.group(1)
            fname = m.group(2)
            cap = ""
            if k + 1 < len(remaining) and re.match(r"^\*.*\*$", remaining[k + 1].strip()):
                cap = remaining[k + 1].strip().strip("*")
            front_img = (fname, alt, cap)
            break

    if img_idx is not None:
        end_skip = img_idx + 1
        if end_skip < len(remaining) and re.match(r"^\*.*\*$", remaining[end_skip].strip()):
            end_skip += 1
        remaining = remaining[:img_idx] + remaining[end_skip:]

    return {
        "title": title,
        "subtitle": subtitle,
        "epigraph": epigraph,
        "coord_note": coord_note,
        "front_img": front_img,
        "body_lines": remaining,
    }


def extract_fig_id_and_caption(raw_cap: str, fallback_num: str) -> tuple[str, str]:
    m = re.match(r"^图\s*([A-Za-z0-9\.]+)[：:]\s*(.+)$", raw_cap.strip())
    if m:
        return f"FIG. {m.group(1)}", m.group(2).strip()
    return f"FIG. {fallback_num}", raw_cap.strip()


def render_body_to_typst(
    filename: str,
    body_lines: list[str],
    diagrams_by_file: dict[str, list[dict[str, Any]]],
    is_appendix: bool,
    sidenote_state: dict[str, Any],
    bold_ctx: dict[str, Any],
) -> str:
    out: list[str] = []
    i = 0
    n = len(body_lines)
    first_prose_done = False
    pending_table_caption: str | None = None
    diag_cursor = 0
    file_diags = diagrams_by_file.get(filename, [])
    in_lexicon = False
    lexicon_started = False
    lex_cat_count = 0
    fig_fallback_idx = 0
    keep_section_from: int | None = None

    def close_lexicon_if_open() -> None:
        nonlocal in_lexicon
        if in_lexicon:
            out.append("]")  # closes #lexicon-section(...)[
            in_lexicon = False

    while i < n:
        line = body_lines[i]
        stripped = line.strip()

        if stripped == "" or stripped == "---":
            i += 1
            continue

        # Mermaid code block
        if stripped.startswith("```mermaid"):
            i += 1
            while i < n and body_lines[i].strip() != "```":
                i += 1
            i += 1
            if diag_cursor < len(file_diags):
                d = file_diags[diag_cursor]
                diag_cursor += 1
                png_path = d["png"]
                fig_label = f"DIAG. {d['index']:02d}"
                diag_title = f"架构图 {d['index']}"
                try:
                    with Image.open(png_path) as dim:
                        max_h = round(min(118.0, max(24.0, 137.0 * (dim.height / dim.width))), 1)
                except Exception:
                    max_h = 112.0
                out.append(
                    f"#infographic-block({typ_str(png_path)}, {typ_str(fig_label)}, {typ_str(diag_title)}, max-h: {max_h}mm)"
                )
            continue

        # Other fenced code blocks (if any)
        if stripped.startswith("```"):
            i += 1
            code_lines = []
            while i < n and body_lines[i].strip() != "```":
                code_lines.append(body_lines[i])
                i += 1
            i += 1
            escaped_code = typ_str("\n".join(code_lines))
            out.append(
                f"#block(width: 100%, fill: paper-alt, inset: 3mm, stroke: (left: 1.5pt + ink))[#raw({escaped_code}, block: true)]"
            )
            continue

        # Image + italic caption
        img_m = re.match(r"^!\[([^\]]*)\]\(\.\./assets/images/([^)]+)\)\s*$", stripped)
        if img_m:
            alt = img_m.group(1)
            fname = img_m.group(2)
            cap_raw = alt
            if i + 1 < n and re.match(r"^\*.*\*$", body_lines[i + 1].strip()):
                cap_raw = body_lines[i + 1].strip().strip("*")
                i += 1
            i += 1
            fig_fallback_idx += 1
            fig_id, cap_clean = extract_fig_id_and_caption(cap_raw, str(fig_fallback_idx))
            jpg_path = str(JPG_CACHE_DIR / (Path(fname).stem + ".jpg"))
            cap_typ = format_inline_typst(cap_clean, None, False)
            out.append(f"#gallery-plate({typ_str(jpg_path)}, {typ_str(fig_id)})[{cap_typ}]")
            continue

        # H2 Heading
        if stripped.startswith("## "):
            keep_section_from = None
            h2_raw = strip_md_inline_to_plain(stripped[3:], keep_stamps=True)
            sidenote_state["sec_count"] = 0

            # Appendix A.5 -> enter Two-Column Print Lexicon!
            if is_appendix and h2_raw.startswith("A.5"):
                out.append(f"#lexicon-section({typ_str(h2_raw)})[")
                in_lexicon = True
                lexicon_started = True
                i += 1
                continue
            elif in_lexicon:
                close_lexicon_if_open()

            # Split optional leading section number "1.1 " or "A.1 "
            hm = re.match(r"^([A-Z]?\d+(?:\.\d+)*)\s+(.+)$", h2_raw)
            if hm:
                num_txt, title_txt = hm.group(1), hm.group(2)
            else:
                num_txt, title_txt = "", h2_raw
            ym = YEAR_RANGE_RE.search(title_txt)
            if ym:
                year_str = ym.group(1)
                display_title = re.sub(
                    r"\s*[（(]" + re.escape(year_str) + r"[）)]\s*$", "", title_txt
                ).strip() or title_txt
                out.append(
                    f"#sec-h2({typ_str(num_txt)}, {typ_str(display_title)}, "
                    f"year: {typ_str(year_str)}, outline-txt: {typ_str(h2_raw)})"
                )
            else:
                out.append(f"#sec-h2({typ_str(num_txt)}, {typ_str(title_txt)})")
            i += 1
            continue

        # H3 Heading
        if stripped.startswith("### "):
            h3_raw = stripped[4:].strip()
            keep_section_from = len(out) if is_appendix and h3_raw.startswith("A.4.2 ") else None
            if in_lexicon:
                lex_cat_count += 1
                out.append(f"#lexicon-cat({heading_str(h3_raw)})")
                i += 1
                continue
            if re.match(r"^表\s*[A-Za-z0-9\-]+", h3_raw):
                pending_table_caption = h3_raw
                i += 1
                continue
            # Also extract compact inline note in H3 if unusually long (e.g. Vol 2 2.6 L263)
            if len(h3_raw) > 52 and "：" in h3_raw:
                head_p, rest_p = h3_raw.split("：", 1)
                out.append(f"#sec-h3({heading_str(head_p)})")
                body_t = format_inline_typst(rest_p.strip(), sidenote_state, True, bold_mode="para", bold_ctx=bold_ctx)
                out.append(body_t + "\n")
            else:
                out.append(f"#sec-h3({heading_str(h3_raw)})")
            i += 1
            continue

        # H4 Heading
        if stripped.startswith("#### "):
            h4_raw = stripped[5:].strip()
            if re.match(r"^表\s*[A-Za-z0-9\-]+", h4_raw):
                pending_table_caption = h4_raw
            else:
                out.append(f"#sec-h4({heading_str(h4_raw)})")
            i += 1
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and re.match(
            r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", body_lines[i + 1]
        ):
            headers = split_md_table_row(line)
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in body_lines[i].strip() and body_lines[i].strip() != "":
                rows.append(split_md_table_row(body_lines[i]))
                i += 1

            # Lexicon mode: render rows as authentic hanging-indent dictionary entries!
            if in_lexicon and len(headers) >= 4:
                for r in rows:
                    zh = strip_md_inline_to_plain(r[1]) if len(r) > 1 else ""
                    en = strip_md_inline_to_plain(r[2]) if len(r) > 2 else ""
                    desc = format_inline_typst(r[3], None, False) if len(r) > 3 else ""
                    out.append(f"#lex-entry({typ_str(zh)}, {typ_str(en)})[{desc}]")
                pending_table_caption = None
                continue

            ncols = len(headers)
            norm_rows = [r + [""] * max(0, ncols - len(r)) for r in rows]
            norm_rows = [r[:ncols] for r in norm_rows]
            cols_spec = compute_table_cols(headers, norm_rows)
            hdr_typ = ", ".join(f"[{format_inline_typst(h, None, False, bold_mode='none')}]" for h in headers)
            row_items = []
            for r in norm_rows:
                row_items.append(
                    "("
                    + ", ".join(
                        f"[{format_inline_typst(c, None, False, bold_mode='table_col0' if (ci == 0 and ncols >= 2) else 'none')}]"
                        for ci, c in enumerate(r)
                    )
                    + ",)"
                )
            rows_typ = "(" + ", ".join(row_items) + ",)"
            cap_arg = (
                f", caption: [{format_inline_typst(pending_table_caption, None, False, bold_mode='none')}]"
                if pending_table_caption
                else ""
            )
            pending_table_caption = None
            out.append(f"#booktabs-table({cols_spec}, ({hdr_typ},), {rows_typ}{cap_arg})")
            # A.4.2 ends with a short comparison immediately before the lexicon page break.
            if keep_section_from is not None:
                section = "\n\n".join(out[keep_section_from:])
                out[keep_section_from:] = [f"#block(width: 100%, breakable: false)[\n{section}\n]"]
                keep_section_from = None
            continue

        # Blockquote -> Archival Dossier Box
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and body_lines[i].strip().startswith(">"):
                bq_lines.append(body_lines[i].strip()[1:].strip())
                i += 1
            # Extract title from first bold line if present
            kicker = "ARCHIVAL NOTE // 档案附记"
            dtitle = ""
            content_lines = bq_lines
            if bq_lines:
                first_l = bq_lines[0]
                m_t = re.match(r"^\*\*([^*]+)\*\*[：:]?\s*(.*)$", first_l)
                if m_t:
                    cand = m_t.group(1).strip()
                    rest = m_t.group(2).strip()
                    if any(k in cand for k in ("纠偏", "谬误", "辟谣", "辨析", "边界", "推论", "实证", "正史", "核心史实", "口径", "核实")):
                        dtitle = re.sub(r"^【([^【】]+)】$", r"\1", cand)
                        content_lines = ([rest] if rest else []) + bq_lines[1:]
            body_chunks = []
            for cl in content_lines:
                if not cl:
                    continue
                if re.match(r"^[-*]\s+", cl):
                    item_txt = re.sub(r"^[-*]\s+", "", cl)
                    body_chunks.append(f"• {format_inline_typst(item_txt, None, False)}")
                else:
                    body_chunks.append(format_inline_typst(cl, None, False))
            body_joined = "\n\n".join(body_chunks)
            # Short notes belong with their heading. Allow long notes and lists to flow.
            can_split = len(body_joined) > 500 or any(
                re.match(r"^(?:•|\d+\.)\s+", item) for item in body_chunks
            )
            split_opt = ", split: true" if can_split else ""
            out.append(f"#dossier-box({typ_str(kicker)}, {typ_str(dtitle)}{split_opt})[{body_joined}]")
            continue

        # Unordered or ordered list -> hanging-indent print entries
        if re.match(r"^(?:[-*]|\d+\.)\s+", stripped):
            list_idx = 0
            while i < n:
                ls = body_lines[i].strip()
                m_ul = re.match(r"^[-*]\s+(.+)$", ls)
                m_ol = re.match(r"^(\d+)\.\s+(.+)$", ls)
                if m_ul:
                    item_body = format_inline_typst(
                        m_ul.group(1),
                        sidenote_state,
                        not in_lexicon,
                        bold_mode="none" if in_lexicon else "entry",
                        bold_ctx=bold_ctx,
                    )
                    out.append(f"#entry-item(\"—\")[{item_body}]")
                    i += 1
                elif m_ol:
                    list_idx += 1
                    item_body = format_inline_typst(
                        m_ol.group(2),
                        sidenote_state,
                        not in_lexicon,
                        bold_mode="none" if in_lexicon else "entry",
                        bold_ctx=bold_ctx,
                    )
                    out.append(f"#entry-item({typ_str(m_ol.group(1) + '.')})[{item_body}]")
                    i += 1
                else:
                    break
            continue

        # Regular paragraph (first prose paragraph of each Volume gets 3-line Drop Cap!)
        para_lines = [stripped]
        i += 1
        while i < n:
            ns = body_lines[i].strip()
            if (
                ns == ""
                or ns == "---"
                or ns.startswith(("#", ">", "```", "![", "|"))
                or re.match(r"^(?:[-*]|\d+\.)\s+", ns)
            ):
                break
            para_lines.append(ns)
            i += 1
        para_raw = " ".join(para_lines)

        if not first_prose_done and not in_lexicon and len(para_raw) >= 40:
            first_prose_done = True
            clean_lead = para_raw.lstrip()
            # Only apply Drop Cap when starting with a plain CJK character
            if re.match(r"^[\u4e00-\u9fff]", clean_lead):
                first_ch = clean_lead[0]
                rest_typ = format_inline_typst(clean_lead[1:], sidenote_state, True, bold_mode="para", bold_ctx=bold_ctx)
                out.append(f"#dropcap-para({typ_str(first_ch)})[{rest_typ}]")
                continue

        para_typ = format_inline_typst(
            para_raw,
            sidenote_state,
            not in_lexicon,
            bold_mode="none" if in_lexicon else "para",
            bold_ctx=bold_ctx,
        )
        # A footnote on the first line can defeat the heading's sticky layout.
        # At 141 mm, about 38 CJK characters fit on a line. Keep short leads intact.
        if (
            out and out[-1].startswith("#sec-h3(")
            and 0 <= para_typ.find("#footnote[") < 38
            and len(para_raw) < 8 * 38
        ):
            para_typ = f"#block(width: 100%, breakable: false)[{para_typ}]"
        out.append(para_typ + "\n")

    if in_lexicon:
        close_lexicon_if_open()

    return "\n\n".join(out)


def count_chapter_audit_stats() -> tuple[int, int, int, int]:
    total_non_ws = 0
    total_cjk = 0
    total_tables = 0
    total_mermaids = 0
    for p in PARTS_CONFIG:
        for entry in p["files"]:
            txt = (CHAPTERS_DIR / entry[0]).read_text(encoding="utf-8")
            total_non_ws += len(re.sub(r"\s+", "", txt))
            total_cjk += len(re.findall(r"[\u4e00-\u9fff]", txt))
            lines = txt.splitlines()
            for idx in range(1, len(lines)):
                if re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", lines[idx]):
                    if "|" in lines[idx - 1]:
                        total_tables += 1
            total_mermaids += sum(1 for ln in lines if ln.strip().startswith("```mermaid"))
    return total_non_ws, total_cjk, total_tables, total_mermaids


def main() -> int:
    out_pdf = OUTPUT_PDF
    args = sys.argv[1:]
    if "--out" in args:
        idx = args.index("--out")
        if idx + 1 >= len(args):
            print("ERROR: --out requires a file path argument")
            return 1
        out_pdf = Path(args[idx + 1]).expanduser().resolve()
        out_pdf.parent.mkdir(parents=True, exist_ok=True)

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE_PATH.exists():
        print(f"ERROR: Missing template {TEMPLATE_PATH}")
        return 1

    manifest_path = DIAG_DIR / "manifest.json"
    if not manifest_path.exists():
        print(f"ERROR: Mermaid manifest missing: {manifest_path}. Run render_mermaid_diagrams.mjs first.")
        return 1

    print("1/4 Optimizing PNG plates to print-quality JPEG cache...")
    total_pngs = optimize_images()
    print(f"    Cached {total_pngs} plates -> {JPG_CACHE_DIR}")

    print("2/4 Generating offline scannable repository QR code...")
    generate_qr_code(REPO_URL, QR_PNG_PATH)

    diag_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    diagrams_by_file: dict[str, list[dict[str, Any]]] = {}
    for d in diag_manifest:
        diagrams_by_file.setdefault(d["chapterFile"], []).append(d)

    total_non_ws, total_cjk, total_tables, total_mermaids = count_chapter_audit_stats()
    stats_en = f"CANON BASELINE: 2026.12\n{total_pngs} PLATES · {total_tables} TABLES · {total_mermaids} DIAGRAMS"
    stats_line = (
        f"四编十部 · {total_non_ws:,} 非空白字符（{total_cjk:,} 汉字）· "
        f"{total_pngs} 幅插画 · {total_tables} 张三线表 · {total_mermaids} 幅信息图"
    )

    print("3/4 Compiling semantic Typst source...")
    cover_jpg = str(JPG_CACHE_DIR / "00-cover-night-city-2077.jpg")
    doc_parts: list[str] = [
        f'#import {typ_str(str(TEMPLATE_PATH))}: *',
        "#show: init-book",
        f"#cover-b({typ_str(cover_jpg)}, {typ_str(stats_en)})",
        "#half-title-page()",
        f"#colophon-page({typ_str(stats_line)})",
        "#editorial-note-page()",
        "#book-toc-page()",
        "#front-matter-mode.update(false)",
        "#counter(page).update(1)",
    ]

    book_seen_terms: set[str] = set()
    for part in PARTS_CONFIG:
        vols_meta = ", ".join(
            f"(num: {typ_str('VOLUME ' + v[1] if v[1] != 'A' else 'APPENDIX A')}, "
            f"title: {typ_str(v[4].split('　')[-1])}, desc: {typ_str(v[7])})"
            for v in part["files"]
        )
        doc_parts.append(
            f"#part-divider({typ_str(part['roman'])}, {typ_str(part['en_label'])}, "
            f"{typ_str(part['cn_title'])}, {typ_str(part['era_range'])}, "
            f"{typ_str(part['epigraph'])}, ({vols_meta},))"
        )

        for entry in part["files"]:
            fn, vnum, vcn, crumb, rhead, era, anchor, _desc = entry
            md_text = (CHAPTERS_DIR / fn).read_text(encoding="utf-8")
            parsed = parse_chapter_front_and_blocks(md_text)
            is_app = fn.startswith("10-")

            if parsed["front_img"]:
                f_name, f_alt, f_cap = parsed["front_img"]
                front_jpg = str(JPG_CACHE_DIR / (Path(f_name).stem + ".jpg"))
                f_id, f_clean = extract_fig_id_and_caption(f_cap or f_alt, vnum)
                front_kicker = f"FRONTISPIECE // {'APPENDIX A' if vnum == 'A' else 'VOLUME ' + vnum}"
                front_title = f_id + "　" + (f_alt[:28] if f_alt else parsed["title"])
                front_caption = f_clean
            else:
                front_jpg = cover_jpg
                front_kicker = "FRONTISPIECE"
                front_title = parsed["title"]
                front_caption = ""

            sidenote_state: dict[str, Any] = {"num": 0, "sec_count": 0}
            bold_ctx: dict[str, Any] = {
                "seen_vol": set(),
                "seen_book": book_seen_terms,
                "is_vol9": fn.startswith("09-"),
            }
            coord_typ = format_inline_typst(parsed["coord_note"], None, False) if parsed["coord_note"] else ""
            epi_typ = format_inline_typst(parsed["epigraph"], None, False) if parsed["epigraph"] else ""
            vol_label = "APPENDIX A" if vnum == "A" else f"VOLUME {vnum}"

            front_cap_typ = format_inline_typst(front_caption, None, False) if front_caption else ""
            doc_parts.append(
                f"#volume-opener({typ_str(vol_label)}, {typ_str(vnum)}, {typ_str(vcn)}, "
                f"{typ_str(crumb)}, {typ_str(rhead)}, {typ_str(parsed['title'])}, "
                f"{typ_str(parsed['subtitle'])}, [{epi_typ}], [{coord_typ}], "
                f"{typ_str(era)}, {typ_str(front_jpg)}, {typ_str(front_kicker)}, "
                f"{typ_str(front_title)}, [{front_cap_typ}], {typ_str(anchor)})"
            )

            body_typ = render_body_to_typst(fn, parsed["body_lines"], diagrams_by_file, is_app, sidenote_state, bold_ctx)
            doc_parts.append(f"#volume-body[\n{body_typ}\n]")

    doc_parts.append(f"#back-cover({typ_str(str(QR_PNG_PATH))}, {typ_str(stats_line)})")

    book_typ_text = "\n\n".join(doc_parts) + "\n"
    if "\x00" in book_typ_text or re.search(r"(?<![A-Za-z0-9\-])S\d\b", book_typ_text.replace("S01", "")):
        nul_n = book_typ_text.count("\x00")
        leaks = re.findall(r"(?:\x00S\d+\x00|标注S\d+)", book_typ_text)
        if nul_n > 0 or leaks:
            raise RuntimeError(f"Sentinel leak detected in book.typ: nul={nul_n}, samples={leaks[:10]}")
    BOOK_TYP_PATH.write_text(book_typ_text, encoding="utf-8")
    print(f"    Wrote {BOOK_TYP_PATH} ({BOOK_TYP_PATH.stat().st_size / 1024:.1f} KB)")

    print("4/4 Compiling PDF with Typst 0.15...")
    proc = subprocess.run(
        ["typst", "compile", "--root", "/", str(BOOK_TYP_PATH), str(out_pdf)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.stderr.strip():
        print("TYPST STDERR:\n" + proc.stderr.strip())
    if proc.returncode != 0:
        print(f"ERROR: Typst compile failed with exit code {proc.returncode}")
        return proc.returncode

    mb = out_pdf.stat().st_size / 1048576
    print(f"SUCCESS: {out_pdf} ({mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
