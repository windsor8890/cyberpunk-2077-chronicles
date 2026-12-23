#!/usr/bin/env python3
"""Merge ten Cyberpunk 2077 worldbuilding chapters into one compendium and validate quality."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

PROJECT_DIR = Path(__file__).resolve().parent.parent
CHAPTERS_DIR = PROJECT_DIR / "chapters"
IMAGES_DIR = PROJECT_DIR / "assets" / "images"
COVER_IMAGE_NAME = "00-cover-night-city-2077.png"
OUTPUT_FILE = PROJECT_DIR / "Cyberpunk-2077-Chronicles.md"

EXPECTED_CHAPTERS = [
    ("01-era-and-chronology.md", "卷一：百年兴衰本纪——大崩溃、公司战争与红潮纪元（1980s–2077前夜）", "PART_I", "上编 · 纪年本纪（主叙事止于 2077；附 2079 尾声）"),
    ("02-main-narratives-and-mysteries.md", "卷二：黑墙黄昏本纪——2077主线、往日之影、塔罗终局与五大暗线", "PART_I", "上编 · 纪年本纪（主叙事止于 2077；附 2079 尾声）"),
    ("03-global-geopolitics-and-orbit.md", "卷三：地缘与轨道志——2077年的全球格局与近地太空", "PART_II", "中编 · 2077 断代书志"),
    ("04-night-city-geography.md", "卷四：夜之城地理志——行政区、地标、狗镇与恶土生态", "PART_II", "中编 · 2077 断代书志"),
    ("05-megacorporations-and-institutions.md", "卷五：巨企与公权志——超级公司、权力机构与资本统治体系", "PART_II", "中编 · 2077 断代书志"),
    ("06-gangs-nomads-and-underworld.md", "卷六：帮派与恶土志——街头九帮、流浪者七大国、幽冥犬与佣兵生态", "PART_II", "中编 · 2077 断代书志"),
    ("07-technology-cyberware-and-net.md", "卷七：科技与黑墙志——义体、赛博精神病、黑墙、游荡AI、灵魂杀手与超梦", "PART_II", "中编 · 2077 断代书志"),
    ("08-society-economy-and-culture.md", "卷八：社会与美学志——折叠民生、四大美学风格、传媒音乐与街头文化", "PART_II", "中编 · 2077 断代书志"),
    ("09-key-figures-and-factions.md", "卷九：群雄列传——关键人物志与阵营关系图谱", "PART_III", "下编 · 人物列传"),
    ("10-appendix-transmedia-and-glossary.md", "附录：戏外正史档案——跨媒介宇宙、演进里程碑与双语术语辞典", "APPENDIX", "附录 · 跨媒介正史档案"),
]

# Phrases strictly forbidden unless appearing inside an explicit negation/errata warning context.
FORBIDDEN_TERMS = [
    "瓦伦丁帮",
    "颂鸟",
    "Project Totem",
    "图腾计划",
    "铁路安检员",
    "丽姿·韦伊",
    "我遵纪守法",
    "黑蓝宝石",
    "抓紧今夜",
    "山上的傻瓜",
    "彩装医",
    "维克托·维克多",
    "维克多·维克多",
    "朱迪·阿尔瓦雷斯",
    "克里·欧罗丹",
    "罗格·阿门迪亚雷斯",
    "瑞贝卡",
    "金古吉",
    "政治归属属",
    "炙热之爱",
    "长岸栈桥",
    "和解公园",
    "黑钢在混乱时刻",
    "稍有损伤",
    "历经巨变",
    "命如野草",
    "死神之舞",
    "企业广场",
    "日本城",
    "安德斯·海尔曼",
    "安德斯·海勒曼",
    "阿尔文协议",
    "阿尔文协定",
    "生物技术平原",
    "生物技术蛋白农场",
    "小中国",
    "布丽姬特",
    "葛洛莉亚",
    "罗曼·卡霍",
    "火风暴：冲击波",
    "风暴冲击波",
    "荒坂佐斋",
    "54 号新闻网",
    "世界新闻服务",
    "保护你的灵魂",
    "守护你的挚爱",
    "小阿尔卡纳",
    "暴虐自动手枪",
    "鲸鱼号",
    "Blood Ritual",
    "TODO",
    "TBD",
    "占位符",
]

# Lines that explicitly warn against a wrong term are allowed to quote it.
NEGATION_MARKERS = [
    "禁用",
    "严禁",
    "误译",
    "误写",
    "错误",
    "并非",
    "绝非",
    "不是",
    "谣言",
    "错把",
    "混淆",
    "纠偏",
    "区分",
    "张冠李戴",
    "常见谬误",
    "民间",
    "而非",
    "旧译",
    "亦译",
]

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


@dataclass
class ChapterStats:
    filename: str
    title: str
    non_ws_chars: int = 0
    cjk_chars: int = 0
    tables: int = 0
    mermaids: int = 0
    images: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def slugify_heading(heading: str) -> str:
    """Create a GitHub-style Markdown anchor slug that preserves CJK characters."""
    text = heading.strip().lower()
    text = re.sub(r"[`*_~]", "", text)
    text = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", text)
    text = re.sub(r"\s+", "-", text.strip())
    text = re.sub(r"-+", "-", text)
    return text


def count_tables(md_text: str) -> int:
    lines = md_text.splitlines()
    count = 0
    for i in range(1, len(lines)):
        if re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", lines[i]):
            if "|" in lines[i - 1]:
                count += 1
    return count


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

    first = non_empty[0]
    first_token = first.split()[0]
    if first_token not in SUPPORTED_MERMAID_TYPES:
        errors.append(
            f"{filename}:{start_line}: Unsupported Mermaid type '{first_token}' "
            f"(allowed: {', '.join(SUPPORTED_MERMAID_TYPES)})"
        )

    for offset, raw in enumerate(lines, start=1):
        lineno = start_line + offset
        stripped = raw.strip()
        if not stripped or stripped.startswith("%%"):
            continue
        if re.search(r"<br\s*/?>|<\/?[a-zA-Z]+>", raw):
            errors.append(f"{filename}:{lineno}: HTML tag found in Mermaid diagram: {stripped[:80]}")

        # Detect unquoted square-bracket node labels containing parentheses or colons or slashes.
        # Ignore quoted labels like ["..."] and cylinder/stadium syntax that already quotes inside.
        for match in re.finditer(r"\[([^\]\"]+)\]", raw):
            inner = match.group(1)
            # Ignore subgraph/style directives or already-nested shapes
            if inner.startswith("(") and inner.endswith(")"):
                continue
            if any(ch in inner for ch in ("(", ")", "（", "）", ":", "：", "/")):
                errors.append(
                    f"{filename}:{lineno}: Unquoted special chars in Mermaid node label [{inner[:60]}]"
                )


def check_forbidden_terms(filename: str, text: str) -> list[str]:
    errors: list[str] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for term in FORBIDDEN_TERMS:
            if term in line:
                # Allow if line is explicitly warning against / debunking this wrong term.
                if term in ("TODO", "TBD", "占位符") or not any(m in line for m in NEGATION_MARKERS):
                    errors.append(f"{filename}:{lineno}: Forbidden term '{term}' found: {line.strip()[:90]}")

        # Check Spider Murphy vs DataKrash conflation on the same sentence/line.
        if "蜘蛛墨菲" in line and ("DataKrash" in line or "数据崩溃" in line or "R.A.B.I.D.S." in line):
            if not any(m in line for m in NEGATION_MARKERS):
                errors.append(
                    f"{filename}:{lineno}: Possible conflation of Spider Murphy with DataKrash: {line.strip()[:90]}"
                )
    return errors


def check_table_numbers(filename: str, text: str, expected_vol: int) -> list[str]:
    """Ensure table labels `表 X-Y` match the chapter's volume number X."""
    if expected_vol > 9:
        return []
    errors: list[str] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for m in re.finditer(r"表\s*(\d+)-\d+", line):
            tbl_vol = int(m.group(1))
            if tbl_vol != expected_vol and not any(neg in line for neg in NEGATION_MARKERS):
                errors.append(
                    f"{filename}:{lineno}: Table number '{m.group(0)}' does not match volume {expected_vol}"
                )
    return errors


def check_section_refs(filename: str, text: str, expected_vol: int) -> list[str]:
    """Catch stale intra-chapter section references such as `详见 3.4.3` or `见 6.5.1 节`."""
    errors: list[str] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for m in re.finditer(r"(?:详见|见|参(?:见)?|见本卷)\s*(\d+)\.\d+\.\d+", line):
            ref_vol = int(m.group(1))
            prefix = line[max(0, m.start() - 4):m.start()]
            if "卷" in prefix:
                continue
            if ref_vol != expected_vol:
                errors.append(
                    f"{filename}:{lineno}: Stale section ref '{m.group(0)}' mismatches volume {expected_vol}"
                )
    return errors


_PROSE_LEAD_RE = re.compile(
    r"^(?:在|与|及|和|对|由|被|为|或|是|把|将|至|自|从|经|据|含|如|即|让|使|向|给|按|依|跟|同|到|于|之|其|这|那|所|等|并|且|而|但|若|则|也|仍|已|曾|正|可|须|应|能|会|称|译|指|约|仅|另|且|包括|以及|以及对|还有|还有在|例如|比如|关于|针对|来自|源自|属于|成为|化身|简称|全称)+"
)
_EN_SKIP_SET = {
    "solo", "net", "ice", "ram", "api", "url", "hud", "vtol", "bd", "xbd", "eb", "ncpd",
    "fia", "nusa", "eec", "fbc", "scsm", "scop", "igta", "igtas", "ihag", "spi", "ptsd",
    "ai", "av", "npc", "dlc", "mod", "mods", "ttrpg", "pdf", "png", "red", "fm", "dj",
    "part", "vol", "patch", "update", "edition", "series", "season", "episode",
}


def check_en_zh_drift(chapter_contents: list[tuple[str, str, str]]) -> list[str]:
    """Warn when the same English proper noun maps to diverging Chinese translations."""
    mapping: dict[str, dict[str, list[str]]] = {}
    pair_re = re.compile(
        r"([\u4e00-\u9fff][\u4e00-\u9fff·•\-0-9]{1,14})（([A-Za-z][A-Za-z0-9\s\-'&\.]{2,38})）"
    )
    for filename, _, text in chapter_contents:
        cleaned = re.sub(r"```.*?```", "", text, flags=re.S)
        for lineno, line in enumerate(cleaned.splitlines(), start=1):
            if any(m in line for m in ("亦译", "旧译", "误译", "禁用", "严禁", "异译")):
                continue
            if line.lstrip().startswith("!["):
                continue
            for m in pair_re.finditer(line):
                zh = _PROSE_LEAD_RE.sub("", m.group(1).strip()).strip("·•-")
                en_raw = re.split(r"[,/;，；：:]", m.group(2))[0].strip().rstrip(".")
                en_norm = re.sub(r"\s+", " ", en_raw).lower()
                if en_norm.startswith("the "):
                    en_norm = en_norm[4:]
                if len(zh) < 2 or len(en_norm) < 4 or en_norm in _EN_SKIP_SET:
                    continue
                if re.search(r"(?:年|月|日|岁|人|页|章|卷|节)$", zh) and en_norm.isdigit():
                    continue
                # Skip common non-proper-noun English phrases with verbs/prepositions or numbers only
                if re.search(r"\d{4}", en_norm) or not re.search(r"[a-z]{3,}", en_norm):
                    continue
                mapping.setdefault(en_norm, {}).setdefault(zh, []).append(f"{filename}:{lineno}")

    warnings: list[str] = []
    for en_norm in sorted(mapping.keys()):
        variants = sorted(mapping[en_norm].keys(), key=len)
        if len(variants) <= 1:
            continue
        # Collapse variants where shorter is an exact substring of a longer form (e.g. 荒坂 vs 荒坂集团)
        distinct_roots: list[str] = []
        for v in variants:
            if not any(v in existing or existing in v for existing in distinct_roots):
                distinct_roots.append(v)
        if len(distinct_roots) > 1:
            details = ", ".join(
                f"{zh} ({', '.join(mapping[en_norm][zh][:2])})"
                for zh in distinct_roots
            )
            warnings.append(f"EN->ZH drift for '{en_norm}': {details}")
    return warnings


def check_metadata_consistency(total_tables: int, total_mermaids: int, total_pngs: int) -> list[str]:
    """Ensure README.md and README.en.md report exact audited counts."""
    errors: list[str] = []
    # English §2.2 splits one table into two. Count each edition independently.
    english_tables = sum(
        count_tables(path.read_text(encoding="utf-8"))
        for path in (PROJECT_DIR / "chapters-en").glob("*.md")
    )
    checks: list[tuple[str, list[tuple[str, str]]]] = [
        (
            "README.md",
            [
                (rf"内嵌\s*(\d+)\s*幅 PNG 图版", str(total_pngs)),
                (rf"共\s*(\d+)\s*幅 PNG", str(total_pngs)),
                (rf"(\d+)\s*张结构化对照表", str(total_tables)),
                (rf"(\d+)\s*幅 Mermaid 架构图", str(total_mermaids)),
                (rf"(\d+)\s*幅(?:矢量架构图|印刷风信息图)", str(total_mermaids)),
                (rf"(\d+)\s*幅插画 \+", str(total_pngs)),
                (r"中文版有\s*(\d+)\s*张表格", str(total_tables)),
                (r"英文版有\s*(\d+)\s*张", str(english_tables)),
                (r"(\d+)\s*幅全彩插画", str(total_pngs)),
                (r"(\d+)\s*组图解", str(total_mermaids)),
            ],
        ),
        (
            "README.en.md",
            [
                (r"(\d+)\s+images, including the cover", str(total_pngs)),
            ],
        ),
    ]
    for rel_name, patterns in checks:
        path = PROJECT_DIR / rel_name
        if not path.exists():
            errors.append(f"Metadata check missing file: {rel_name}")
            continue
        content = path.read_text(encoding="utf-8")
        for pat, expected in patterns:
            matches = re.findall(pat, content)
            if not matches:
                errors.append(f"{rel_name}: Expected metadata pattern not found: {pat}")
                continue
            for found in matches:
                if found != expected:
                    errors.append(
                        f"{rel_name}: Metadata mismatch for pattern '{pat}': found {found}, expected {expected}"
                    )
    return errors


def check_relative_links(filename: str, text: str) -> list[str]:
    errors: list[str] = []
    # Strip fenced code blocks before scanning links.
    cleaned = re.sub(r"```.*?```", "", text, flags=re.S)
    for match in re.finditer(r"(?<!!)\[[^\]]+\]\((\./[^)#]+)(#[^)]*)?\)", cleaned):
        rel_target = match.group(1)
        resolved = (CHAPTERS_DIR / rel_target).resolve()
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
                w, h = im.size
                if w <= 0 or h <= 0:
                    errors.append(f"{label}: Invalid image dimensions ({w}x{h}) for '{raw_target}'")
        except Exception as exc:
            errors.append(f"{label}: Unreadable image '{raw_target}': {exc}")
            continue
        if resolved.parent == IMAGES_DIR.resolve():
            referenced.add(resolved.name)
    return count, errors


def rewrite_chapter_for_compendium(text: str, anchor_map: dict[str, str]) -> str:
    """Convert chapter-relative links and image paths for the merged root-level compendium."""
    def repl(match: re.Match[str]) -> str:
        label = match.group(1)
        target_file = match.group(2)
        if target_file in anchor_map:
            return f"[{label}](#{anchor_map[target_file]})"
        return match.group(0)

    rewritten = re.sub(r"(?<!!)\[([^\]]+)\]\(\./([^)#/]+\.md)(?:#[^)]*)?\)", repl, text)
    rewritten = rewritten.replace("(../assets/images/", "(./assets/images/")
    return rewritten


def main() -> int:
    check_only = "--check" in sys.argv
    if not CHAPTERS_DIR.exists():
        print(f"ERROR: Chapters directory missing: {CHAPTERS_DIR}")
        return 1

    all_actual = sorted(p.name for p in CHAPTERS_DIR.iterdir() if p.is_file() and p.suffix == ".md")
    expected_names = [fn for fn, *_ in EXPECTED_CHAPTERS]
    extra_files = [fn for fn in all_actual if fn not in expected_names]

    stats_list: list[ChapterStats] = []
    chapter_contents: list[tuple[str, str, str]] = []
    anchor_map: dict[str, str] = {}
    referenced_images: set[str] = set()
    global_errors: list[str] = []

    if extra_files:
        global_errors.append(f"Unexpected extra markdown files in chapters/: {extra_files}")

    if not IMAGES_DIR.exists():
        disk_pngs: list[str] = []
    else:
        all_img_entries = sorted(p.name for p in IMAGES_DIR.iterdir() if p.is_file())
        non_png = [name for name in all_img_entries if not name.lower().endswith(".png")]
        if non_png:
            global_errors.append(f"Non-PNG files found in assets/images/: {non_png}")
        disk_pngs = [name for name in all_img_entries if name.lower().endswith(".png")]

    illustrated_mode = len(disk_pngs) > 0

    # Validate README.md images (required), and GALLERY.md if present.
    aux_image_counts: dict[str, int] = {}
    for aux_name, required in (("README.md", True), ("GALLERY.md", False)):
        aux_path = PROJECT_DIR / aux_name
        if not aux_path.exists():
            if required:
                global_errors.append(f"Missing required project file: {aux_name}")
            continue
        aux_count, aux_errs = check_images_in_file(aux_name, aux_path.read_text(encoding="utf-8"), PROJECT_DIR, referenced_images)
        aux_image_counts[aux_name] = aux_count
        global_errors.extend(aux_errs)

    for vol_idx, (filename, expected_title, part_code, part_title) in enumerate(EXPECTED_CHAPTERS, start=1):
        path = CHAPTERS_DIR / filename
        st = ChapterStats(filename=filename, title=expected_title)
        if not path.exists():
            st.errors.append(f"{filename}: Missing chapter file")
            stats_list.append(st)
            continue

        text = path.read_text(encoding="utf-8")
        st.non_ws_chars = len(re.sub(r"\s+", "", text))
        st.cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
        st.tables = count_tables(text)

        first_heading_match = re.search(r"^#\s+(.+)$", text, flags=re.M)
        if not first_heading_match:
            st.errors.append(f"{filename}: Missing level-1 (# ) heading")
            actual_title = expected_title
        else:
            actual_title = first_heading_match.group(1).strip()

        anchor_map[filename] = slugify_heading(actual_title)

        if st.non_ws_chars < 3500:
            st.errors.append(
                f"{filename}: Too short ({st.non_ws_chars} non-whitespace chars; minimum is 3500)"
            )

        mermaid_count, mermaid_errs = validate_mermaid_blocks(filename, text)
        st.mermaids = mermaid_count
        st.errors.extend(mermaid_errs)

        st.errors.extend(check_forbidden_terms(filename, text))
        st.errors.extend(check_table_numbers(filename, text, vol_idx))
        st.errors.extend(check_section_refs(filename, text, vol_idx))
        st.errors.extend(check_relative_links(filename, text))
        img_count, img_errs = check_images_in_file(filename, text, CHAPTERS_DIR, referenced_images)
        st.images = img_count
        st.errors.extend(img_errs)

        stats_list.append(st)
        chapter_contents.append((filename, actual_title, text))

    # Check orphan images and PNG integrity only when illustrated_mode is active
    if illustrated_mode:
        orphans = sorted(set(disk_pngs) - referenced_images)
        if orphans:
            global_errors.append(f"Orphan unreferenced PNG files in assets/images/: {orphans}")

        for name in disk_pngs:
            fpath = IMAGES_DIR / name
            try:
                with Image.open(fpath) as im:
                    if im.format != "PNG":
                        global_errors.append(f"assets/images/{name}: Expected PNG format, got {im.format}")
            except Exception as exc:
                global_errors.append(f"assets/images/{name}: Corrupt image file: {exc}")

    # Print report
    mode_label = "Illustrated Edition" if illustrated_mode else "Clean Text Edition"
    print(f"=== Cyberpunk 2077 Chronicles Audit ({mode_label}) ===")
    total_non_ws = 0
    total_cjk = 0
    total_tables = 0
    total_mermaids = 0
    total_chapter_images = 0

    for st in stats_list:
        total_non_ws += st.non_ws_chars
        total_cjk += st.cjk_chars
        total_tables += st.tables
        total_mermaids += st.mermaids
        total_chapter_images += st.images
        status = "PASS" if not st.errors else f"FAIL ({len(st.errors)})"
        print(
            f"[{status}] {st.filename:<40} "
            f"non_ws={st.non_ws_chars:>6}  cjk={st.cjk_chars:>5}  "
            f"tables={st.tables:>2}  mermaid={st.mermaids:>2}  images={st.images:>2}"
        )
        for err in st.errors:
            print(f"    - {err}")

    global_errors.extend(check_metadata_consistency(total_tables, total_mermaids, len(disk_pngs)))
    drift_warnings = check_en_zh_drift(chapter_contents)
    total_errors = len(global_errors) + sum(len(st.errors) for st in stats_list)

    for err in global_errors:
        print(f"[GLOBAL FAIL] {err}")

    for warn in drift_warnings:
        print(f"[WARN] {warn}")

    print(
        f"AUX IMAGES: README.md={aux_image_counts.get('README.md', 0)} | "
        f"GALLERY.md={aux_image_counts.get('GALLERY.md', 0)} | "
        f"chapter_embeds={total_chapter_images} | "
        f"disk_pngs={len(disk_pngs)} | referenced_unique={len(referenced_images)}"
    )
    print(
        f"TOTAL: non_ws={total_non_ws} | cjk={total_cjk} | "
        f"tables={total_tables} | mermaid={total_mermaids} | "
        f"images={len(disk_pngs)} | warnings={len(drift_warnings)} | errors={total_errors}"
    )

    if total_errors > 0:
        print("Audit FAILED. Fix reported issues before final delivery.")
        return 1

    if check_only:
        print("Audit PASSED (--check mode, output file not rewritten).")
        return 0

    # Assemble merged single-volume chronicles grouped into four parts
    file_to_part = {fn: (pc, pt) for fn, _, pc, pt in EXPECTED_CHAPTERS}
    toc_lines = ["## 全书总目录", ""]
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
        for sub_match in re.finditer(r"^##\s+(.+)$", text, flags=re.M):
            sub_title = sub_match.group(1).strip()
            toc_lines.append(f"  - [{sub_title}](#{slugify_heading(sub_title)})")

    has_cover = illustrated_mode and COVER_IMAGE_NAME in disk_pngs
    title_line = (
        "# 《赛博朋克2077编年史》（全彩概念插画版）"
        if illustrated_mode
        else "# 《赛博朋克2077编年史》"
    )
    subtitle_line = (
        "> **副标题**：夜之城兴衰、2077 断代书志与黑墙黄昏全录（主叙事止于 2077；另收 2078 动画与 2079《高塔》尾声 · 截至 2026 年 12 月正史）"
        if illustrated_mode
        else "> **副标题**：夜之城兴衰、2077 断代书志与黑墙黄昏全录（主叙事止于 2077；另收 2078 动画与 2079《高塔》尾声 · 精校文字版）"
    )
    scale_line = (
        f"> **全书体例**：上编纪年本纪（2 卷）· 中编断代书志（6 卷）· 下编人物列传（1 卷）· 附录跨媒介档案｜总计约 {total_non_ws:,} 字符（含 {total_cjk:,} 汉字）· {len(disk_pngs)} 幅图版 · {total_tables} 张对照表 · {total_mermaids} 幅架构图"
        if illustrated_mode
        else f"> **全书体例**：上编纪年本纪（2 卷）· 中编断代书志（6 卷）· 下编人物列传（1 卷）· 附录跨媒介档案｜总计约 {total_non_ws:,} 字符（含 {total_cjk:,} 汉字）· {total_tables} 张对照表 · {total_mermaids} 幅架构图"
    )
    header_lines = [title_line, ""]
    if has_cover:
        header_lines.extend([
            f"![《赛博朋克2077编年史》封面](./assets/images/{COVER_IMAGE_NAME})",
            "*封面：2077 年加州黄金黄昏下的夜之城（Night City）——棕榈树大道、复古楔形跑车、NCART 单轨、全息锦鲤与黑红荒坂塔。*",
            "",
        ])
    header_lines.extend([
        subtitle_line,
        ">",
        scale_line,
        ">",
        "> **正史范围**：整合 R. Talsorian Games《Cyberpunk 2013 / 2020 / RED》与《边缘行者任务套件（2024）》、CD PROJEKT RED《赛博朋克2077》本体及《往日之影》、Patch 2.3（2025.07）、Patch 2.5（2026.10）与 Patch 2.51（2026.12）、Netflix《边缘行者》第一季（2022）及第二季（2026.10）、官方设定集《The World of Cyberpunk 2077》、小说《绝非巧合》（*No Coincidence*）与 Dark Horse 漫画系列。",
        ">",
        "> **体例声明**：借鉴纪传体，按“纪年本纪 · 2077 断代书志 · 人物列传 · 跨媒介附录”四编分卷，严格区分【官方正史/游戏实证】与【社区主流考据推论】；总目录与跨卷索引均支持文内锚点直达。",
        ">",
        f"> **版权声明**：非官方免费同人考据项目（图文免费阅读与分享，脚本按 MIT 开源），与 CD PROJEKT RED 及 R. Talsorian Games 无关；全书 {len(disk_pngs)} 幅同人概念插画为 AI 辅助生成并经人工校验，仅供非商业同人视觉呈现，严禁商用倒卖。",
        "",
        "---",
        "",
        "\n".join(toc_lines),
        "",
        "---",
        "",
    ])
    header = "\n".join(header_lines)

    body_parts: list[str] = []
    for filename, _, text in chapter_contents:
        rewritten = rewrite_chapter_for_compendium(text.strip(), anchor_map)
        body_parts.append(rewritten)

    merged = header + "\n\n---\n\n".join(body_parts) + "\n"
    OUTPUT_FILE.write_text(merged, encoding="utf-8")

    # Post-build verification of merged compendium image paths
    merged_ref: set[str] = set()
    merged_img_count, merged_img_errs = check_images_in_file(OUTPUT_FILE.name, merged, PROJECT_DIR, merged_ref)
    if merged_img_errs:
        for err in merged_img_errs:
            print(f"[OUTPUT FAIL] {err}")
        return 1

    print(
        f"Successfully built compendium: {OUTPUT_FILE} ({len(merged):,} chars, "
        f"{merged_img_count} embedded images, {len(merged_ref)} unique PNGs verified)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
