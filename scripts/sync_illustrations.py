#!/usr/bin/env python3
"""Synchronize Cyberpunk 2077 subsection illustrations across chapters, GALLERY.md, README.md, and build."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

PROJECT_DIR = Path(__file__).resolve().parent.parent
CHAPTERS_DIR = PROJECT_DIR / "chapters"
IMAGES_DIR = PROJECT_DIR / "assets" / "images"
MANIFEST_PATH = PROJECT_DIR / "assets" / "subsection_manifest.json"
GALLERY_PATH = PROJECT_DIR / "GALLERY.md"
README_PATH = PROJECT_DIR / "README.md"
BUILD_SCRIPT = PROJECT_DIR / "scripts" / "build_compendium.py"

COVER_IMAGE = "00-cover-night-city-2077.png"
VOL10_MOSAIC = "10-vol10-visual-archive-mosaic.png"

VOL_TITLES = {
    1: "卷一：百年兴衰本纪——大崩溃、公司战争与红潮纪元（1980s–2077前夜）",
    2: "卷二：黑墙黄昏本纪——2077主线、往日之影、塔罗终局与五大暗线",
    3: "卷三：地缘与轨道志——2077年的全球格局与近地太空",
    4: "卷四：夜之城地理志——行政区、地标、狗镇与恶土生态",
    5: "卷五：巨企与公权志——超级公司、权力机构与资本统治体系",
    6: "卷六：帮派与恶土志——街头九帮、流浪者七大国、幽冥犬与佣兵生态",
    7: "卷七：科技与黑墙志——义体、赛博精神病、黑墙、游荡AI、灵魂杀手与超梦",
    8: "卷八：社会与美学志——折叠民生、四大美学风格、传媒音乐与街头文化",
    9: "卷九：群雄列传——关键人物志与阵营关系图谱",
    10: "附录：戏外正史档案——跨媒介宇宙、演进里程碑与双语术语辞典",
}

VOL_PARTS = {
    1: "上编 · 纪年本纪",
    2: "上编 · 纪年本纪",
    3: "中编 · 2077 断代书志",
    4: "中编 · 2077 断代书志",
    5: "中编 · 2077 断代书志",
    6: "中编 · 2077 断代书志",
    7: "中编 · 2077 断代书志",
    8: "中编 · 2077 断代书志",
    9: "下编 · 人物列传",
    10: "附录 · 跨媒介正史档案",
}


def is_valid_png(path: Path) -> tuple[bool, int, int]:
    if not path.exists() or not path.is_file() or path.stat().st_size == 0:
        return False, 0, 0
    try:
        with Image.open(path) as im:
            if im.format != "PNG":
                return False, 0, 0
            w, h = im.size
            return (w > 0 and h > 0), w, h
    except Exception:
        return False, 0, 0


def sync_chapter_file(chapter_file: str, entries: list[dict], all_managed_files: set[str]) -> None:
    path = CHAPTERS_DIR / chapter_file
    if not path.exists():
        raise FileNotFoundError(f"Chapter file missing: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()

    # Step 1: Remove any existing managed subsection image block (+ caption line right after it)
    cleaned: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^!\[[^\]]*\]\(\.\./assets/images/([^)]+)\)\s*$", line.strip())
        if m and m.group(1) in all_managed_files:
            # Skip image line
            i += 1
            # Skip immediately following italic caption line if present
            if i < len(lines) and re.match(r"^\*.*\*$", lines[i].strip()):
                i += 1
            # Skip single trailing blank line left behind by previous insert
            if i < len(lines) and lines[i].strip() == "":
                # Only skip if previous kept line is also blank or a heading
                if cleaned and (cleaned[-1].strip() == "" or cleaned[-1].startswith("#")):
                    i += 1
            continue
        cleaned.append(line)
        i += 1

    # Collapse accidental extra blank lines directly under headings
    normalized: list[str] = []
    for line in cleaned:
        if line.strip() == "" and normalized and normalized[-1].strip() == "":
            continue
        normalized.append(line)

    # Step 2: Insert done entries right beneath their exact section_heading
    by_heading = {e["section_heading"].strip(): e for e in entries if e["status"] == "done"}
    found_headings: set[str] = set()
    final_lines: list[str] = []

    for line in normalized:
        final_lines.append(line)
        stripped = line.strip()
        if stripped in by_heading:
            if stripped in found_headings:
                raise ValueError(f"{chapter_file}: Duplicate heading '{stripped}'")
            found_headings.add(stripped)
            entry = by_heading[stripped]
            final_lines.append("")
            final_lines.append(f"![{entry['alt']}](../assets/images/{entry['image_file']})")
            final_lines.append(entry["caption"])

    missing = set(by_heading.keys()) - found_headings
    if missing:
        raise ValueError(f"{chapter_file}: Heading(s) not found: {sorted(missing)}")

    # Ensure trailing single newline
    text_out = "\n".join(final_lines).rstrip() + "\n"
    # Clean any accidental triple newline
    text_out = re.sub(r"\n{3,}", "\n\n", text_out)
    path.write_text(text_out, encoding="utf-8")


def write_gallery(manifest: list[dict], dims: dict[str, tuple[int, int]]) -> None:
    done_list = [e for e in manifest if e["status"] == "done"]
    pending_list = [e for e in manifest if e["status"] == "pending"]
    total = len(manifest)
    cover_ok, cw, ch = is_valid_png(IMAGES_DIR / COVER_IMAGE)
    mosaic_ok, mw, mh = is_valid_png(IMAGES_DIR / VOL10_MOSAIC)
    total_pngs = len(done_list) + (1 if cover_ok else 0) + (1 if mosaic_ok else 0)

    status_badge = (
        f"✅ 全部 {total} / {total} 个正文小节已完成（全书总计 {total_pngs} 幅 PNG 图版）"
        if not pending_list
        else f"🔄 正文小节插画进度：**{len(done_list)} / {total}**（待接力补画 **{len(pending_list)}** 幅；当前总计 **{total_pngs}** 幅 PNG 图版）"
    )

    lines: list[str] = [
        "# 《赛博朋克2077编年史》同人概念插画图鉴（GALLERY）",
        "",
        f"> **实时进度**：{status_badge}  ",
        "> **视觉基准与声明**：严格贴合《赛博朋克2077》游戏实机与官方设定集《*The World of Cyberpunk 2077*》美学。全部 " + str(total_pngs) + " 幅插画均由 **AI 辅助生成并经人工设定校验**（无官方 Logo、无水印、无明星肖像），仅限非商业同人交流，并非官方原画，严禁倒卖。",
        "",
        "- 返回导读首页：[README.md](./README.md) · 协议与免责声明：[LICENSE](./LICENSE)",
        "- 查看美术规范与清单：[assets/ART_DIRECTION.md](./assets/ART_DIRECTION.md) · [assets/subsection_manifest.json](./assets/subsection_manifest.json)",
        "- 阅读单卷全彩插画合集版：[Cyberpunk-2077-Chronicles.md](./Cyberpunk-2077-Chronicles.md)",
        "",
        "---",
        "",
    ]

    if cover_ok:
        lines.extend([
            "## 封面：2077 年加州黄金黄昏下的夜之城",
            "",
            f"![《赛博朋克2077编年史》全书封面：夜之城黄金黄昏](./assets/images/{COVER_IMAGE})",
            "",
            f"- **图版**：`{COVER_IMAGE}`（{cw}×{ch} PNG）· **光影**：黄金黄昏入夜",
            "- **入口**：[README.md](./README.md) · [单卷合集版](./Cyberpunk-2077-Chronicles.md)",
            "",
            "---",
            "",
        ])

    for vol in range(1, 11):
        vol_entries = [e for e in manifest if e["volume"] == vol]
        vol_done = [e for e in vol_entries if e["status"] == "done"]
        lines.append(f"## {VOL_PARTS[vol]}｜{VOL_TITLES[vol]}（{len(vol_done)} / {len(vol_entries)}）")
        lines.append("")

        if vol == 10 and mosaic_ok:
            lines.extend([
                "### 附录总览：同人概念插画视觉档案拼图（3×3）",
                "",
                f"![全书同人概念插画视觉档案索引拼图](./assets/images/{VOL10_MOSAIC})",
                "",
                f"- **图版**：`{VOL10_MOSAIC}`（{mw}×{mh} PNG）· **所属分卷**：[附录](./chapters/10-appendix-transmedia-and-glossary.md)",
                "",
            ])

        if not vol_done:
            lines.append("> *本卷正文小节插画已排入全自动跨周期接力队列，将在配额重置后依次补齐。*")
            lines.append("")
        else:
            for e in vol_done:
                w, h = dims[e["image_file"]]
                heading_label = re.sub(r"^#+\s+", "", e["section_heading"]).strip()
                lines.extend([
                    f"### {heading_label}",
                    "",
                    f"![{e['alt']}](./assets/images/{e['image_file']})",
                    "",
                    f"{e['caption']}  ",
                    f"- **图版**：`{e['image_file']}`（{w}×{h} PNG）· **光影**：{e['lighting']} · **跳转**：[{e['chapter_file']}](./chapters/{e['chapter_file']})",
                    "",
                ])
        lines.extend(["---", ""])

    if pending_list:
        lines.extend([
            f"## 待接力补画小节清单（{len(pending_list)} 幅）",
            "",
            "| 小节 | 目标文件名 | 光影基调 | 所属章节 |",
            "| --- | --- | --- | --- |",
        ])
        for e in pending_list:
            label = re.sub(r"^#+\s+", "", e["section_heading"]).strip()
            lines.append(f"| {label} | `{e['image_file']}` | {e['lighting']} | [{e['chapter_file']}](./chapters/{e['chapter_file']}) |")
        lines.append("")

    GALLERY_PATH.write_text("\n".join(lines), encoding="utf-8")


def count_chapter_metrics() -> tuple[int, int]:
    total_tables = 0
    total_mermaids = 0
    for path in sorted(CHAPTERS_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        for i in range(1, len(lines)):
            if re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", lines[i]):
                if "|" in lines[i - 1]:
                    total_tables += 1
        total_mermaids += sum(1 for line in lines if line.strip().startswith("```mermaid"))
    return total_tables, total_mermaids


def update_readme(
    done_count: int, total_count: int, total_pngs: int, total_tables: int, total_mermaids: int
) -> None:
    if not README_PATH.exists():
        return
    text = README_PATH.read_text(encoding="utf-8")
    progress_note = (
        f"全书封面 + 全部 {total_count} 幅正文专题与小节插画 + 附录总览拼图，共 {total_pngs} 幅 PNG"
        if done_count == total_count
        else f"正文小节进度 {done_count} / {total_count}，当前共 {total_pngs} 幅 PNG 图版，正按配额周期自动接力补画"
    )
    text = re.sub(
        r"^- \*\*单卷完整合集版.*$",
        f"- **单卷完整合集版（全彩插画版）**：[Cyberpunk-2077-Chronicles.md](./Cyberpunk-2077-Chronicles.md)（内嵌 {total_pngs} 幅 PNG 图版，{progress_note}；含 {total_tables} 张结构化对照表、{total_mermaids} 幅 Mermaid 架构图与四编总目录）",
        text,
        flags=re.M,
    )
    text = re.sub(
        r"\d+\s*幅插画 \+ \d+\s*幅矢量架构图",
        f"{total_pngs} 幅插画 + {total_mermaids} 幅矢量架构图",
        text,
    )
    text = re.sub(
        r"^- \*\*(?:正宗 2077 |同人)概念插画图鉴\*\*.*$",
        f"- **同人概念插画图鉴**：[GALLERY.md](./GALLERY.md)（{progress_note}；附实时进度、光影标签并可跳转至对应分卷）",
        text,
        flags=re.M,
    )
    text = re.sub(
        r"（\d+\s*幅 PNG 格式/尺寸/零断图/零孤立引用全部通过）",
        f"（{total_pngs} 幅 PNG 格式/尺寸/零断图/零孤立引用全部通过）",
        text,
    )
    text = re.sub(r"全部 \d+ 幅概念插画", f"全部 {total_pngs} 幅概念插画", text)
    README_PATH.write_text(text, encoding="utf-8")


def main() -> int:
    if not MANIFEST_PATH.exists():
        print(f"ERROR: Manifest missing: {MANIFEST_PATH}")
        return 1

    manifest: list[dict] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    all_managed_files = {e["image_file"] for e in manifest}
    dims: dict[str, tuple[int, int]] = {}

    for e in manifest:
        ok, w, h = is_valid_png(IMAGES_DIR / e["image_file"])
        e["status"] = "done" if ok else "pending"
        if ok:
            dims[e["image_file"]] = (w, h)

    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    done_count = sum(1 for e in manifest if e["status"] == "done")
    pending_count = sum(1 for e in manifest if e["status"] == "pending")
    cover_ok = is_valid_png(IMAGES_DIR / COVER_IMAGE)[0]
    mosaic_ok = is_valid_png(IMAGES_DIR / VOL10_MOSAIC)[0]
    total_pngs = done_count + (1 if cover_ok else 0) + (1 if mosaic_ok else 0)

    # Sync all 10 chapters
    chapters_grouped: dict[str, list[dict]] = {}
    for e in manifest:
        chapters_grouped.setdefault(e["chapter_file"], []).append(e)

    for chapter_file in sorted(chapters_grouped.keys()):
        sync_chapter_file(chapter_file, chapters_grouped[chapter_file], all_managed_files)

    total_tables, total_mermaids = count_chapter_metrics()
    write_gallery(manifest, dims)
    update_readme(done_count, len(manifest), total_pngs, total_tables, total_mermaids)

    print(
        f"manifest: done={done_count}, pending={pending_count}, total={len(manifest)} | "
        f"total_pngs={total_pngs} (cover={int(cover_ok)}, vol10_mosaic={int(mosaic_ok)}) | "
        f"tables={total_tables} | mermaid={total_mermaids}"
    )

    proc = subprocess.run([sys.executable, str(BUILD_SCRIPT)], check=False)
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
