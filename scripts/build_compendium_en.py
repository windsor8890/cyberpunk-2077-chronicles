#!/usr/bin/env python3
"""Merge ten English Chronicles of Cyberpunk 2077 chapters into Cyberpunk-2077-Chronicles-EN.md,
generate GALLERY-EN.md, and validate strict structural & editorial parity against chapters/*.md.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

PROJECT_DIR = Path(__file__).resolve().parent.parent
ZH_CHAPTERS_DIR = PROJECT_DIR / "chapters"
EN_CHAPTERS_DIR = PROJECT_DIR / "chapters-en"
IMAGES_DIR = PROJECT_DIR / "assets" / "images"
MANIFEST_PATH = PROJECT_DIR / "assets" / "subsection_manifest.json"
COVER_IMAGE_NAME = "00-cover-night-city-2077.png"
VOL10_MOSAIC = "10-vol10-visual-archive-mosaic.png"
OUTPUT_COMPENDIUM = PROJECT_DIR / "Cyberpunk-2077-Chronicles-EN.md"
OUTPUT_GALLERY = PROJECT_DIR / "GALLERY-EN.md"

EXPECTED_CHAPTERS = [
    ("01-era-and-chronology.md", "PART_I", "Part I · Chronicles"),
    ("02-main-narratives-and-mysteries.md", "PART_I", "Part I · Chronicles"),
    ("03-global-geopolitics-and-orbit.md", "PART_II", "Part II · Treatises of 2077"),
    ("04-night-city-geography.md", "PART_II", "Part II · Treatises of 2077"),
    ("05-megacorporations-and-institutions.md", "PART_II", "Part II · Treatises of 2077"),
    ("06-gangs-nomads-and-underworld.md", "PART_II", "Part II · Treatises of 2077"),
    ("07-technology-cyberware-and-net.md", "PART_II", "Part II · Treatises of 2077"),
    ("08-society-economy-and-culture.md", "PART_II", "Part II · Treatises of 2077"),
    ("09-key-figures-and-factions.md", "PART_III", "Part III · Biographies"),
    ("10-appendix-transmedia-and-glossary.md", "APPENDIX", "Appendix · Reference"),
]

LIGHTING_EN_MAP = {
    "冷灰金属工业应急灯与猩红核心光": "Cold emergency lights and a crimson glow",
    "刺眼正午街头烈日与红蓝警示灯": "Midday sun and flashing red and blue lights",
    "加州琥珀靛蓝暮色与猩红探照光": "Red searchlights at dusk in California",
    "华丽翡翠绿与暖香槟金宴会光": "Emerald and gold ballroom lighting",
    "南加州正午烈日": "Noon sun in Southern California",
    "四格独立精准棚拍/实景光": "Studio and outdoor lighting across four portraits",
    "圣洁冷白青光与绯红核心点缀": "Cool white light with a touch of red",
    "壮烈血橙琥珀落日逆光": "Figures backlit by an orange sunset",
    "壮阔紫橙黄昏机场透光大厅": "Purple and orange twilight through terminal windows",
    "复古暖橙钨丝灯室内光": "Warm tungsten light",
    "夕阳余晖混合电青屏幕冷光": "Sunset and cool screen light",
    "太空硬光强对比": "Direct sunlight in orbit",
    "宁静温暖琥珀金色斜阳": "Low golden sunlight",
    "庄严深蓝琥珀暮色": "Blue and amber twilight",
    "明亮暖白斜阳工业工作室光": "Slanting sunlight in a workshop",
    "明亮洁净白青科技实验室光": "Cool white laboratory lighting",
    "明媚奢华加州烈日午后": "Bright afternoon sun in California",
    "明媚温暖午后百叶窗斜阳": "Afternoon sunlight through Venetian blinds",
    "明朗加州上午阳光": "Clear California morning",
    "明澈冷暖平衡未来感工作室日景": "Studio daylight with warm and cool reflections",
    "明澈赤道正午烈日与蓝天": "Midday sun near the equator",
    "明艳黄昏霓虹与暖光市集": "Neon and warm stall lights at dusk",
    "明锐正午高对比阳光与玻璃反光": "Noon sun reflected in glass",
    "昏暗车内电青明黄屏光对比窗外晴空黄昏": "Blue and yellow monitors in a dark van at dusk",
    "晴朗冷暖对照双联日景": "Two views in warm and cool daylight",
    "晴朗蓝天沙漠正午": "A clear desert sky at noon",
    "暖灰阴天午后与刺眼红烟": "Red smoke in gray afternoon light",
    "暮色暖阳斜照混凝土墙": "Evening sunlight on concrete",
    "极简冷白大理石豪宅与暗室红蓝辉光": "White marble and the glow of hidden monitors",
    "极高饱和赛博黄洋红电青与冷月白光": "Neon signs and cool moonlight",
    "核爆白橙强光与深红暮色逆光": "A white flash against a red sky",
    "正午强日照沙漠暖白光": "Direct desert sunlight at noon",
    "洁净明亮工业室内日光与青色屏幕光": "Daylight and blue monitors in a workshop",
    "洁净明亮日光画室与建筑灯光": "Studio windows and overhead lights",
    "深邃红金秋日暮色庭院": "Autumn light in a courtyard at dusk",
    "清爽加州晴朗下午日光": "Clear afternoon light in California",
    "温暖灿烂金色落日余晖": "Golden light at sunset",
    "温暖金红工业港口黄昏": "Sunset over an industrial harbor",
    "炙热琥珀黄昏与刺眼蓝红警灯": "Red and blue police lights at sunset",
    "炽烈海上斜阳与战火浓烟": "Low sun through smoke at sea",
    "烈日强光穿透浓重灰白坠机烟柱": "Sunlight through dust and smoke",
    "琥珀暮色极简高空内饰": "Amber light in a high-rise suite",
    "白昼血橙尘霾强光": "Daylight through red dust",
    "硬朗晴朗上午工业日光": "Morning light on an industrial airfield",
    "神圣正午强光尘埃光柱与品红明黄屏幕光": "Shafts of sunlight and the glow of an arcade screen",
    "纯黑虚空点云脉冲": "Pulses of light against black",
    "金色海湾晨雾与冷峻钢灰反光": "Morning mist over the bay and reflections on steel",
    "阴霾白昼微冷日光与红橙股灾屏光": "Red stock displays under overcast skies",
    "高对比青红琥珀室内酒吧光": "Blue, red, and amber bar lighting",
    "高饱和品红金橙黄昏": "Magenta and gold at dusk",
    "高饱和电光夜景与清澈明月银光": "City lights under a full moon",
    "高饱和舞台激光洋红青黄爆闪": "Pink, blue, and yellow stage lights",
    "高饱和艳俗霓虹夜景": "Bright neon reflected in wet pavement",
    "高饱和霓虹夜景与暖黄串灯": "Neon and warm strings of lights",
    "高饱和黄昏转霓虹鲜明光影": "Neon signs lighting up at dusk",
    "鲜明洋红与电青工作室霓虹光": "Pink and blue lights in an editing studio",
    "鲜活暖琥珀灯笼与高饱和青黄街灯": "Lanterns and bright streetlights",
    "黄金午后加州清晰航拍日光": "Aerial view in late afternoon sun",
}

SUPPORTED_MERMAID_TYPES = (
    "flowchart",
    "graph",
    "sequenceDiagram",
    "stateDiagram",
    "stateDiagram-v2",
    "classDiagram",
    "erDiagram",
    "xychart-beta",
)

NEGATION_MARKERS = (
    "not ", "never", "distinct", "separate", "separation", "unlike", "misconception", "myth",
    "confused", "confuse", "confusing", "conflate", "conflating", "do not", "don't", "whereas",
    "no official", "no standalone", "officially skipped", "non-canon", "does not exist",
    "there is no", "debunk", "mistake", "erroneous", "falsely", "instead of", "rather than",
    "unconfirmed", "no update", "no patch", "clarification", "errata", "wrong", "incorrect",
)

FORBIDDEN_EXACT = [
    ("TODO", True),
    ("placeholder", True),
    ("Project Totem", False),
    ("Blood Ritual", False),
    ("Update 2.4", False),
    ("Patch 2.4", False),
]

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
REDUNDANT_PAREN_RE = re.compile(r"\b([A-Za-z][A-Za-z0-9'\-\s]{2,28})\s*\(\s*\1\s*\)", re.I)


@dataclass
class ChapterStats:
    filename: str
    title: str
    words: int = 0
    h2_count: int = 0
    tables: int = 0
    mermaids: int = 0
    images: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def slugify_heading(heading: str) -> str:
    """Create a GitHub-style Markdown anchor slug for English/mixed headings."""
    text = heading.strip().lower()
    text = re.sub(r"[`*~]", "", text)
    text = re.sub(r"[^\w -]", "", text)
    # GitHub keeps both spaces around a removed '&' or em dash as two hyphens.
    return text.strip().replace(" ", "-")


def check_internal_links(markdown: str) -> list[str]:
    """Check the actual TOC and reference fragments, ignoring diagram code."""
    headings: set[str] = set()
    links = []
    in_code = False
    for number, line in enumerate(markdown.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        heading = re.match(r"^#{1,6}\s+(.+)$", line)
        if heading:
            base = slugify_heading(heading[1])
            slug = base
            suffix = 0
            while slug in headings:
                suffix += 1
                slug = f"{base}-{suffix}"
            headings.add(slug)
        links.extend((number, target) for target in re.findall(r"\]\(#([^)]+)\)", line))
    return [f"Line {n}: no heading for #{target}" for n, target in links if target not in headings]


def check_table_parity(filename: str, english: str, chinese: str) -> list[str]:
    """Compare data rows in order, including both views of the same ending table."""
    def tables(text: str) -> list[list[str]]:
        blocks = re.findall(r"(?m)^(?:\|.*\n){2,}", text + "\n")
        return [block.splitlines()[2:] for block in blocks]

    en = tables(english)
    zh = tables(chinese)
    if len(en) != count_tables(english) or len(zh) != count_tables(chinese):
        return [f"{filename}: invalid table header or separator"]
    if filename == "02-main-narratives-and-mysteries.md":
        parts = re.split(r"(?m)^### Table 2-2[ab]\b", english)
        if len(parts) != 3 or not re.search(r"(?ms)^### Table 2-2a\b.*^### Table 2-2b\b", english):
            return [f"{filename}: expected Tables 2-2a and 2-2b"]
        index = len(tables(parts[0]))
        if len(tables(parts[1])) != 1 or not tables(parts[2]):
            return [f"{filename}: missing ending table"]
        routes = [[row.split("|")[1].strip() for row in block] for block in en[index:index + 2]]
        if not routes[0] or "" in routes[0] or routes[0] != routes[1] or len(set(routes[0])) != len(routes[0]):
            return [f"{filename}: ending routes must match in both tables and appear once each"]
        en.pop(index + 1)
    en_rows = [len(rows) for rows in en]
    zh_rows = [len(rows) for rows in zh]
    if en_rows != zh_rows:
        return [f"{filename}: table row counts differ (EN={en_rows}, ZH={zh_rows})"]
    return []


def count_tables(md_text: str) -> int:
    lines = md_text.splitlines()
    count = 0
    for i in range(1, len(lines)):
        if re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", lines[i]):
            if "|" in lines[i - 1]:
                count += 1
    return count


def count_h2(md_text: str) -> int:
    cleaned = re.sub(r"```.*?```", "", md_text, flags=re.S)
    return len(re.findall(r"^##\s+", cleaned, flags=re.M))


def extract_chapter_images(md_text: str) -> list[str]:
    cleaned = re.sub(r"```.*?```", "", md_text, flags=re.S)
    names: list[str] = []
    for m in re.finditer(r"!\[[^\]]*\]\(\.\./assets/images/([^)]+)\)", cleaned):
        names.append(m.group(1).strip())
    return names


def validate_mermaid_blocks(filename: str, text: str) -> tuple[int, list[str]]:
    errors: list[str] = []
    lines = text.splitlines()
    in_mermaid = False
    block_start = 0
    block_lines: list[str] = []
    count = 0

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not in_mermaid and stripped.startswith("```mermaid"):
            in_mermaid = True
            block_start = idx
            block_lines = []
            count += 1
            continue
        if in_mermaid and stripped == "```":
            in_mermaid = False
            _check_single_mermaid(filename, block_start, block_lines, errors)
            continue
        if in_mermaid:
            block_lines.append(line)

    if in_mermaid:
        errors.append(f"{filename}:{block_start}: Unclosed ```mermaid code fence")

    return count, errors


def _check_single_mermaid(filename: str, start_line: int, lines: list[str], errors: list[str]) -> None:
    non_empty = [l.strip() for l in lines if l.strip() and not l.strip().startswith("%%")]
    if not non_empty:
        errors.append(f"{filename}:{start_line}: Empty Mermaid diagram block")
        return

    first_token = non_empty[0].split()[0]
    if first_token not in SUPPORTED_MERMAID_TYPES:
        errors.append(
            f"{filename}:{start_line}: Unsupported Mermaid type '{first_token}'"
        )

    for offset, raw in enumerate(lines, start=1):
        lineno = start_line + offset
        stripped = raw.strip()
        if not stripped or stripped.startswith("%%"):
            continue
        if CJK_RE.search(raw):
            errors.append(f"{filename}:{lineno}: CJK characters inside Mermaid block: {stripped[:80]}")
        if re.search(r"<br\s*/?>|<\/?[a-zA-Z]+>", raw):
            errors.append(f"{filename}:{lineno}: HTML tag found in Mermaid diagram: {stripped[:80]}")
        for match in re.finditer(r"\[([^\]\"]+)\]", raw):
            inner = match.group(1)
            if inner.startswith("(") and inner.endswith(")"):
                continue
            if any(ch in inner for ch in ("(", ")", ":", "/")):
                errors.append(
                    f"{filename}:{lineno}: Unquoted special chars in Mermaid node label [{inner[:60]}]"
                )


def check_cjk_and_brackets(filename: str, text: str) -> list[str]:
    """Flag leftover CJK outside Appendix A.5 and any full-width 【】 brackets anywhere."""
    errors: list[str] = []
    allow_a5 = filename.startswith("10-")
    in_a5 = False

    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if allow_a5 and re.match(r"^##\s+A\.5\b", stripped):
            in_a5 = True
        elif allow_a5 and in_a5 and re.match(r"^##\s+A\.[6-9]\b", stripped):
            in_a5 = False

        if "【" in line or "】" in line:
            errors.append(f"{filename}:{lineno}: Leftover Chinese bracket 【】 found: {stripped[:90]}")

        if not in_a5 and CJK_RE.search(line):
            errors.append(f"{filename}:{lineno}: CJK character leak outside Appendix A.5: {stripped[:90]}")

    return errors


def check_anti_myth_and_placeholders(filename: str, text: str) -> list[str]:
    errors: list[str] = []
    cleaned = re.sub(r"```.*?```", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    for lineno, line in enumerate(cleaned.splitlines(), start=1):
        low = line.lower().replace("*", "")
        is_neg = any(m in low for m in NEGATION_MARKERS)

        if re.search(r"\bTBD\b", line):
            errors.append(f"{filename}:{lineno}: Bare placeholder 'TBD' found: {line.strip()[:90]}")

        for term, always_ban in FORBIDDEN_EXACT:
            if term.lower() in low and (always_ban or not is_neg):
                errors.append(f"{filename}:{lineno}: Forbidden term '{term}' found: {line.strip()[:90]}")

        # Adjacent sentences often identify the two netrunners separately.
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", line.replace("*", "")):
            claim = sentence.lower()
            if ("spider murphy" in claim and ("datakrash" in claim or "r.a.b.i.d.s." in claim)
                    and not any(marker in claim for marker in NEGATION_MARKERS)):
                errors.append(
                    f"{filename}:{lineno}: Possible Spider Murphy / DataKrash conflation: {line.strip()[:90]}"
                )

        # Catch redundant `Term (Term)` calques
        for m in REDUNDANT_PAREN_RE.finditer(line):
            word = m.group(1).strip()
            if word.lower() not in ("patch", "vol", "note"):
                errors.append(f"{filename}:{lineno}: Redundant parenthetical '{m.group(0)}'")

    return errors


def check_relative_links(filename: str, text: str) -> list[str]:
    errors: list[str] = []
    cleaned = re.sub(r"```.*?```", "", text, flags=re.S)
    for match in re.finditer(r"(?<!!)\[[^\]]+\]\((\./[^)#]+)(#[^)]*)?\)", cleaned):
        rel_target = match.group(1)
        resolved = (EN_CHAPTERS_DIR / rel_target).resolve()
        if not resolved.exists():
            errors.append(f"{filename}: Broken relative link target '{rel_target}'")
    return errors


def check_images_in_file(label: str, text: str, base_dir: Path, referenced: set[str]) -> tuple[int, list[str]]:
    errors: list[str] = []
    cleaned = re.sub(r"```.*?```", "", text, flags=re.S)
    count = 0
    for match in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", cleaned):
        raw_target = match.group(1).strip()
        if raw_target.startswith(("http://", "https://", "data:")):
            continue
        count += 1
        resolved = (base_dir / raw_target).resolve()
        if not resolved.exists() or not resolved.is_file():
            errors.append(f"{label}: Broken image link '{raw_target}'")
            continue
        if resolved.stat().st_size == 0:
            errors.append(f"{label}: Empty image file '{raw_target}'")
            continue
        try:
            with Image.open(resolved) as im:
                if im.format != "PNG" or im.size[0] <= 0 or im.size[1] <= 0:
                    errors.append(f"{label}: Invalid PNG '{raw_target}' ({im.format} {im.size})")
        except Exception as exc:
            errors.append(f"{label}: Unreadable image '{raw_target}': {exc}")
            continue
        if resolved.parent == IMAGES_DIR.resolve():
            referenced.add(resolved.name)
    return count, errors


def rewrite_chapter_for_compendium(text: str, anchor_map: dict[str, str]) -> str:
    def repl(match: re.Match[str]) -> str:
        label = match.group(1)
        target_file = match.group(2)
        fragment = match.group(3)
        if target_file in anchor_map:
            return f"[{label}](#{fragment or anchor_map[target_file]})"
        return match.group(0)

    rewritten = re.sub(r"(?<!!)\[([^\]]+)\]\(\./([^)#/]+\.md)(?:#([^)]+))?\)", repl, text)
    rewritten = rewritten.replace("(../assets/images/", "(./assets/images/")
    return rewritten


def parse_en_image_metadata() -> dict[str, dict[str, str]]:
    """Extract English alt text, italic caption, and enclosing section heading for each image."""
    meta: dict[str, dict[str, str]] = {}
    for filename, _, _ in EXPECTED_CHAPTERS:
        path = EN_CHAPTERS_DIR / filename
        if not path.exists():
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        cur_heading = ""
        for idx, line in enumerate(lines):
            stripped = line.strip()
            if re.match(r"^#{2,4}\s+", stripped):
                cur_heading = re.sub(r"^#{2,4}\s+", "", stripped).strip()
            m = re.match(r"^!\[([^\]]*)\]\(\.\./assets/images/([^)]+)\)\s*$", stripped)
            if m:
                alt = m.group(1).strip()
                img_file = m.group(2).strip()
                cap = ""
                if idx + 1 < len(lines) and re.match(r"^\*.*\*$", lines[idx + 1].strip()):
                    cap = lines[idx + 1].strip()
                meta[img_file] = {
                    "alt": alt,
                    "caption": cap,
                    "heading": cur_heading,
                    "chapter_file": filename,
                }
    return meta


def build_gallery_en() -> str:
    manifest: list[dict] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_meta = parse_en_image_metadata()

    def png_dims(name: str) -> tuple[int, int]:
        with Image.open(IMAGES_DIR / name) as im:
            return im.size

    cw, ch = png_dims(COVER_IMAGE_NAME)
    mw, mh = png_dims(VOL10_MOSAIC)
    total_pngs = len(manifest) + 2

    lines: list[str] = [
        "# Chronicles of Cyberpunk 2077 — Illustration Gallery",
        "",
        "[English edition](./Cyberpunk-2077-Chronicles-EN.md) · [Reading guide](./README.en.md) · [Chinese gallery](./GALLERY.md)",
        "",
        f"This collection of {total_pngs} images includes the cover, {len(manifest)} section illustrations, "
        "and a mosaic of scenes from all nine volumes. Each illustration links back to its section in the book.",
        "",
        "These unofficial fan illustrations draw on *Cyberpunk 2077* and *The World of Cyberpunk 2077*. "
        "The editor reviewed the AI-assisted illustrations for consistency with the setting and checked for "
        "official logos, watermarks, and celebrity likenesses. For noncommercial use only. Do not resell.",
        "",
        "[Art direction and prompts](./assets/ART_DIRECTION.md) · [Image manifest](./assets/subsection_manifest.json) · [License](./LICENSE)",
        "",
        "---",
        "",
        "## Night City at Dusk, 2077",
        "",
        f"![A train crosses a palm-lined avenue beneath holographic koi at sunset](./assets/images/{COVER_IMAGE_NAME})",
        "",
        f"Cover · {cw} × {ch} px · Golden dusk · `{COVER_IMAGE_NAME}`",
        "",
        "---",
        "",
    ]

    vol_titles_en: dict[int, str] = {}
    for vol_idx, (fn, _, _) in enumerate(EXPECTED_CHAPTERS, start=1):
        txt = (EN_CHAPTERS_DIR / fn).read_text(encoding="utf-8")
        m = re.search(r"^#\s+(.+)$", txt, flags=re.M)
        vol_titles_en[vol_idx] = m.group(1).strip() if m else fn

    for vol in range(1, 11):
        vol_entries = [e for e in manifest if e["volume"] == vol]
        lines.append(f"## {vol_titles_en[vol]}")
        lines.append("")

        if vol == 10:
            mos_meta = en_meta.get(VOL10_MOSAIC, {})
            mos_alt = mos_meta.get("alt", "3x3 Overview Mosaic of the Chronicles Visual Archive")
            mos_cap = mos_meta.get("caption", "")
            lines.extend([
                "### A View from Each Volume",
                "",
                f"![{mos_alt}](./assets/images/{VOL10_MOSAIC})",
                "",
            ])
            if mos_cap:
                lines.extend([mos_cap, ""])
            lines.extend([
                f"[Open Appendix A](./chapters-en/10-appendix-transmedia-and-glossary.md) · {mw} × {mh} px · `{VOL10_MOSAIC}`",
                "",
            ])

        for e in vol_entries:
            img_file = e["image_file"]
            w, h = png_dims(img_file)
            info = en_meta.get(img_file, {})
            heading_label = info.get("heading") or e["section_heading"].lstrip("# ").strip()
            alt = info.get("alt") or e["alt"]
            cap = info.get("caption") or ""
            light_en = LIGHTING_EN_MAP.get(e["lighting"], e["lighting"])
            ch_file = e["chapter_file"]
            section = slugify_heading(heading_label)
            lines.extend([
                f"### {heading_label}",
                "",
                f"![{alt}](./assets/images/{img_file})",
                "",
            ])
            if cap:
                lines.extend([cap, ""])
            lines.extend([
                f"[Read this section](./chapters-en/{ch_file}#{section}) · {light_en} · {w} × {h} px · `{img_file}`",
                "",
            ])
        lines.extend(["---", ""])

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    check_only = "--check" in sys.argv
    if not EN_CHAPTERS_DIR.exists():
        print(f"ERROR: English chapters directory missing: {EN_CHAPTERS_DIR}")
        return 1

    expected_names = [fn for fn, *_ in EXPECTED_CHAPTERS]
    actual_names = sorted(p.name for p in EN_CHAPTERS_DIR.iterdir() if p.is_file() and p.suffix == ".md")
    extra_files = [fn for fn in actual_names if fn not in expected_names]
    global_errors: list[str] = []

    if extra_files:
        global_errors.append(f"Unexpected extra markdown files in chapters-en/: {extra_files}")

    disk_pngs = sorted(p.name for p in IMAGES_DIR.iterdir() if p.is_file() and p.name.lower().endswith(".png"))
    referenced_images: set[str] = {COVER_IMAGE_NAME} if COVER_IMAGE_NAME in disk_pngs else set()

    stats_list: list[ChapterStats] = []
    chapter_contents: list[tuple[str, str, str]] = []
    anchor_map: dict[str, str] = {}

    for filename, part_code, part_title in EXPECTED_CHAPTERS:
        en_path = EN_CHAPTERS_DIR / filename
        zh_path = ZH_CHAPTERS_DIR / filename
        st = ChapterStats(filename=filename, title=filename)
        if not en_path.exists():
            st.errors.append(f"{filename}: Missing English chapter file")
            stats_list.append(st)
            continue

        en_text = en_path.read_text(encoding="utf-8")
        zh_text = zh_path.read_text(encoding="utf-8") if zh_path.exists() else ""

        h1_m = re.search(r"^#\s+(.+)$", en_text, flags=re.M)
        if not h1_m:
            st.errors.append(f"{filename}: Missing level-1 (# ) heading")
            actual_title = filename
        else:
            actual_title = h1_m.group(1).strip()
        st.title = actual_title
        anchor_map[filename] = slugify_heading(actual_title)

        st.words = len(re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", en_text))
        if st.words < 1800:
            st.errors.append(f"{filename}: Too short ({st.words} words; minimum is 1800)")

        st.h2_count = count_h2(en_text)
        zh_h2_count = count_h2(zh_text)
        if st.h2_count != zh_h2_count:
            st.errors.append(f"{filename}: H2 count mismatch (EN={st.h2_count}, ZH={zh_h2_count})")

        st.tables = count_tables(en_text)
        st.errors.extend(check_table_parity(filename, en_text, zh_text))

        mermaid_count, mermaid_errs = validate_mermaid_blocks(filename, en_text)
        st.mermaids = mermaid_count
        zh_mermaids = sum(1 for ln in zh_text.splitlines() if ln.strip().startswith("```mermaid"))
        if st.mermaids != zh_mermaids:
            st.errors.append(f"{filename}: Mermaid count mismatch (EN={st.mermaids}, ZH={zh_mermaids})")
        st.errors.extend(mermaid_errs)

        en_imgs = extract_chapter_images(en_text)
        zh_imgs = extract_chapter_images(zh_text)
        if en_imgs != zh_imgs:
            st.errors.append(
                f"{filename}: Image list or order mismatch vs ZH (missing={sorted(set(zh_imgs)-set(en_imgs))}, "
                f"extra={sorted(set(en_imgs)-set(zh_imgs))})"
            )

        img_count, img_errs = check_images_in_file(filename, en_text, EN_CHAPTERS_DIR, referenced_images)
        st.images = img_count
        st.errors.extend(img_errs)

        st.errors.extend(check_cjk_and_brackets(filename, en_text))
        st.errors.extend(check_anti_myth_and_placeholders(filename, en_text))
        st.errors.extend(check_relative_links(filename, en_text))

        stats_list.append(st)
        chapter_contents.append((filename, actual_title, en_text))

    orphans = sorted(set(disk_pngs) - referenced_images)
    if orphans:
        global_errors.append(f"Orphan unreferenced PNGs vs chapters-en/: {orphans}")

    print("=== Chronicles of Cyberpunk 2077 Audit (English Edition) ===")
    total_words = 0
    total_tables = 0
    total_mermaids = 0
    total_chapter_images = 0

    for st in stats_list:
        total_words += st.words
        total_tables += st.tables
        total_mermaids += st.mermaids
        total_chapter_images += st.images
        status = "PASS" if not st.errors else f"FAIL ({len(st.errors)})"
        print(
            f"[{status}] {st.filename:<40} "
            f"words={st.words:>5}  h2={st.h2_count:>2}  "
            f"tables={st.tables:>2}  mermaid={st.mermaids:>2}  images={st.images:>2}"
        )
        for err in st.errors:
            print(f"    - {err}")

    total_errors = len(global_errors) + sum(len(st.errors) for st in stats_list)
    for err in global_errors:
        print(f"[GLOBAL FAIL] {err}")

    print(
        f"TOTAL: words={total_words} | tables={total_tables} | mermaid={total_mermaids} | "
        f"chapter_embeds={total_chapter_images} | unique_pngs={len(referenced_images)}/{len(disk_pngs)} | errors={total_errors}"
    )

    if total_errors > 0:
        print("English Audit FAILED. Fix reported issues before publishing.")
        return 1

    # Build in memory in both modes so --check exercises generated navigation too.
    file_to_part = {fn: (pc, pt) for fn, pc, pt in EXPECTED_CHAPTERS}
    toc_lines = ["## Table of Contents", ""]
    current_part = None
    for filename, actual_title, text in chapter_contents:
        part_code, part_title = file_to_part[filename]
        if part_code != current_part:
            if current_part is not None:
                toc_lines.append("")
            toc_lines.append(f"### {part_title}")
            toc_lines.append("")
            current_part = part_code
        toc_lines.append(f"- [{actual_title}](#{anchor_map[filename]})")
        cleaned_no_code = re.sub(r"```.*?```", "", text, flags=re.S)
        for sub_m in re.finditer(r"^##\s+(.+)$", cleaned_no_code, flags=re.M):
            sub_title = sub_m.group(1).strip()
            toc_lines.append(f"  - [{sub_title}](#{slugify_heading(sub_title)})")

    header_lines = [
        "# Chronicles of Cyberpunk 2077 — Illustrated Edition",
        "",
        f"![A train crosses a palm-lined avenue beneath holographic koi at sunset](./assets/images/{COVER_IMAGE_NAME})",
        "*Night City, 2077. An NCART train passes beneath Arasaka Tower as the sun sets over the California coast.*",
        "",
        "Richard Night set out to build a city free of crime. By 2077, anyone with a hundred eddies can buy "
        "a pistol from a vending machine. How did his city get here?",
        "",
        "The first two volumes trace a century of upheaval and follow V through *Cyberpunk 2077* and *Phantom Liberty*. "
        "Six thematic volumes explore who holds power and how people live. The biographies connect the people "
        "behind the events. Appendix A covers the books, games, and anime and includes a bilingual glossary.",
        "",
        "> **Spoilers throughout.** The book covers the major endings, both *Edgerunners* stories, "
        "and the 2079 epilogue to *The Tower*. That epilogue follows one possible ending.",
        "",
        "This edition draws on material published through December 2026, including Patch 2.51. "
        "[CANON / IN-GAME] marks evidence from the works, [COMMUNITY THEORY] marks interpretations by players, "
        "and [UNCONFIRMED / UNDISCLOSED] marks questions the sources leave open.",
        "",
        f"{len(disk_pngs)} images · {total_tables} tables · {total_mermaids} diagrams · "
        "[Illustration gallery](./GALLERY-EN.md) · [Reading guide](./README.en.md) · [Simplified Chinese edition](./Cyberpunk-2077-Chronicles.md)",
        "",
        "This unofficial, noncommercial fan chronicle is independent of CD PROJEKT RED and R. Talsorian Games. "
        "The illustrations were made with AI assistance and reviewed by hand. Keep attribution intact. "
        "Free to read and share. Do not resell. See the [license](./LICENSE) for the CC BY-NC-ND 4.0 "
        "terms for the book and illustrations and the MIT terms for the scripts.",
        "",
        "---",
        "",
        "\n".join(toc_lines),
        "",
        "---",
        "",
    ]

    body_parts = [rewrite_chapter_for_compendium(text.strip(), anchor_map) for _, _, text in chapter_contents]
    merged = "\n".join(header_lines) + "\n\n---\n\n".join(body_parts) + "\n"
    link_errors = check_internal_links(merged)
    for error in link_errors:
        print(f"[OUTPUT FAIL] {error}")
    if link_errors:
        return 1

    # Verify merged compendium images
    merged_ref: set[str] = set()
    merged_img_count, merged_img_errs = check_images_in_file(OUTPUT_COMPENDIUM.name, merged, PROJECT_DIR, merged_ref)
    if merged_img_errs:
        for err in merged_img_errs:
            print(f"[OUTPUT FAIL] {err}")
        return 1

    gallery = build_gallery_en()
    if CJK_RE.search(gallery):
        print("[OUTPUT FAIL] GALLERY-EN.md contains unexpected CJK characters!")
        return 1

    outputs = {OUTPUT_COMPENDIUM: merged, OUTPUT_GALLERY: gallery}
    if check_only:
        stale = [path.name for path, data in outputs.items()
                 if not path.is_file() or path.read_text(encoding="utf-8") != data]
        if stale:
            print("[OUTPUT FAIL] Rebuild the English edition: " + ", ".join(stale))
            return 1
        print("English audit passed. No output files were written.")
        return 0
    for path, data in outputs.items():
        path.write_text(data, encoding="utf-8")

    print(
        f"Successfully built {OUTPUT_COMPENDIUM.name} ({len(merged):,} chars, {merged_img_count} embedded images, "
        f"{len(merged_ref)} unique PNGs) and {OUTPUT_GALLERY.name}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
