"""Render the Simplified Chinese book's 18 Mermaid sources as mobile-readable SVGs.

Reuses the verified graph parser and print/mobile layouts from `print_diagrams_en.py`
with CJK-aware line wrapping and macOS Chinese font metrics, eliminating any runtime
dependency on external Mermaid/Chrome temp caches.
"""

from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache
from html import escape
from pathlib import Path

from PIL import ImageFont

import print_diagrams_en as pde

CJK_FONT_CANDIDATES = (
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
)

ZH_DIAGRAM_TITLES = (
    "从大崩溃到夜之城：百年演进全景",
    "本体主线与天台终局分叉图",
    "《往日之影》双翼与四国王分支",
    "2077 年全球地缘格局",
    "近地轨道与月球殖民竞赛",
    "夜之城六大行政区及子分区",
    "巨型企业与公权机构统治架构",
    "荒坂三派系与外部竞争格局",
    "街头九大帮派与地盘分布",
    "恶土流浪者七大国谱系",
    "中间人网络与佣兵生态",
    "从旧网数据崩溃到黑墙与塞诺苏尔",
    "2077 年阶级折叠与寿命鸿沟",
    "四大美学风格演进",
    "宗教信仰与街头仪式",
    "夜之城关键人物与阵营关系网",
    "跨媒介正史时间线（1988–2026）",
    "多媒介叙事联动图谱",
)

_TOKEN_RE = re.compile(r"[A-Za-z0-9_.\-/+:']+|[\u4e00-\u9fff]|[^\s]")
_OPENING_PUNCT = set("《（(“‘[【")


@lru_cache(maxsize=2)
def _cjk_typeface(bold: bool = False):
    for candidate in CJK_FONT_CANDIDATES:
        if Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, 100, index=int(bold))
            except Exception:
                return ImageFont.truetype(candidate, 100, index=0)
    return None


def _measure_text(text: str, size: float, bold: bool = False) -> float:
    face = _cjk_typeface(bold)
    if face is not None:
        return face.getlength(text) * size / 100.0
    # Fallback estimate when no CJK system font is present
    total = 0.0
    for ch in text:
        total += size * (1.02 if ord(ch) > 127 else 0.56)
    return total


def wrap_cjk(label: str, width: float, size: float, bold: bool = False) -> list[str]:
    """Wrap mixed Chinese/English text cleanly to fit within `width` points.

    Avoids orphaned opening punctuation at line ends and prefers breaking
    before `→` in arrow chains so quest titles stay intact.
    """
    limit = max(width * 0.96, size * 2.0)
    lines: list[str] = []
    for raw_part in label.splitlines():
        tokens = _TOKEN_RE.findall(raw_part)
        if not tokens:
            lines.append("")
            continue
        cur = ""
        for idx, tok in enumerate(tokens):
            # Prefer breaking before `→` when the arrow + following segment would overflow
            if tok == "→" and cur:
                rest_tokens = [tok]
                for nxt in tokens[idx + 1 :]:
                    if nxt == "→":
                        break
                    rest_tokens.append(nxt)
                rest_preview = "".join(rest_tokens)
                if _measure_text(cur + rest_preview, size, bold) > limit:
                    lines.append(cur.strip())
                    cur = tok
                    continue

            sep = (
                " "
                if (
                    cur
                    and re.match(r"^[A-Za-z0-9]", cur[-1])
                    and re.match(r"^[A-Za-z0-9]", tok[0])
                )
                else ""
            )
            cand = cur + sep + tok
            if cur and _measure_text(cand, size, bold) > limit:
                # Never leave opening punctuation (`《（(“‘[【`) dangling at line end
                carry = ""
                trimmed = cur.rstrip()
                while trimmed and trimmed[-1] in _OPENING_PUNCT:
                    carry = trimmed[-1] + carry
                    trimmed = trimmed[:-1]
                if trimmed:
                    lines.append(trimmed.strip())
                    cur = carry + tok
                else:
                    lines.append(cur.strip())
                    cur = tok
            else:
                cur = cand
        if cur:
            lines.append(cur.strip())
    return lines or [""]


class CjkSheet(pde.Sheet):
    """SVG sheet with CJK-aware auto-fitting text and mobile-safe font stack."""

    def text(self, lines, x, y, size, ink=pde.INK, bold=False, left=False):
        """Emit CJK-safe SVG text without splitting on `→` or using Latin font metrics."""
        weight = 700 if bold else 400
        align = "start" if left else "middle"
        offsets = [
            y + size * (0.33 + 1.16 * (j - (len(lines) - 1) / 2))
            for j in range(len(lines))
        ]
        if len(lines) == 1:
            self.shapes.append(
                f'<text x="{x}" y="{offsets[0]:.2f}" font-size="{size}" '
                f'fill="{ink}" font-weight="{weight}" text-anchor="{align}">'
                f"{escape(lines[0])}</text>"
            )
            return
        tspans = "".join(
            f'<tspan x="{x}" y="{base:.2f}">{escape(line)}</tspan>'
            for line, base in zip(lines, offsets)
        )
        self.shapes.append(
            f'<text x="{x}" font-size="{size}" '
            f'fill="{ink}" font-weight="{weight}" text-anchor="{align}">'
            f"{tspans}</text>"
        )

    def node(self, key, x, y, width, height=24, *, bold=False, size=8.35):
        text = self.g.label(key)
        cur_size = min(size, 8.2)
        lines = wrap_cjk(text, width - 6, cur_size, bold)
        while len(lines) * cur_size * 1.18 > height - 2 and cur_size > 5.4:
            cur_size = round(cur_size - 0.35, 2)
            lines = wrap_cjk(text, width - 6, cur_size, bold)
        self.boxes[key] = (x, y, width, height)
        self.rect(x - width / 2, y - height / 2, width, height, "#EAE5DB" if bold else "white")
        self.text(lines, x, y, cur_size, pde.INK, bold)

    def link(self, src, dst, sides="bt", *, bus=None, route=(), tag=None):
        start = self.port(src, sides[0])
        finish = self.port(dst, sides[1])
        x, y = start
        xx, yy = finish
        if bus is not None:
            route = [(x, bus), (xx, bus)] if sides[0] in "bt" else [(bus, y), (bus, yy)]
        label, dotted, arrow, both = self.g.edge(src, dst)
        self.path([start, *route, finish], dotted, arrow, both)
        if label:
            tx, ty, tw = tag or ((xx + x) / 2, (y + yy) / 2, 108)
            lines = wrap_cjk(label, tw - 4, 7.1)
            th = 8.4 * len(lines) + 2
            self.rect(tx - tw / 2, ty - th / 2, tw, th, pde.PAPER, "none")
            self.text(lines, tx, ty, 7.1, pde.RED)

    def svg(self):
        height = int(self.height + 5.5)
        return "\n".join(
            [
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{pde.WIDTH}" height="{height}" '
                f'viewBox="0 0 {pde.WIDTH} {height}" '
                'font-family="PingFang SC, Hiragino Sans GB, STHeiti, Noto Sans CJK SC, sans-serif">',
                f'<rect width="{pde.WIDTH}" height="{height}" fill="{pde.PAPER}"/>',
                *self.paths,
                *self.shapes,
                "</svg>",
            ]
        )


def _extract_graph_summary(g: pde.Graph) -> list[str]:
    """Generate a concise searchable text list of groups and directed relationships."""
    lines: list[str] = []
    edge_nodes = {nid for pair in g.edges for nid in pair}

    # Include subgraph member listings when members are not direct edge endpoints (e.g. Diagram 07)
    for grp in g.groups:
        members = [
            g.nodes.get(k, k)
            for k, parent in g.members.items()
            if parent == grp and k not in edge_nodes
        ]
        if members:
            grp_title = g.nodes.get(grp, grp)
            lines.append(f"{grp_title}：{'、'.join(members)}")

    # Disambiguate nodes sharing an identical label via their incoming parent route (e.g. Diagram 03)
    label_counts = Counter(g.nodes.values())
    parents: dict[str, list[str]] = {}
    for src, dst in g.edges:
        parents.setdefault(dst, []).append(src)

    def display_node(nid: str) -> str:
        base = g.nodes.get(nid, nid)
        if label_counts[base] > 1:
            ps = parents.get(nid, [])
            if len(ps) == 1:
                p_lbl = g.nodes.get(ps[0], ps[0])
                p_short = re.sub(r"[（(][^）)]*[）)]\s*$", "", p_lbl).strip()
                if p_short:
                    return f"{base}（{p_short}路线）"
        return base

    for (src, dst), (label, _dotted, arrow, both) in g.edges.items():
        s_txt = display_node(src)
        d_txt = display_node(dst)
        conn = " ↔ " if both else (" → " if arrow else " — ")
        if label:
            lines.append(f"{s_txt}{conn}[{label}] {d_txt}")
        else:
            lines.append(f"{s_txt}{conn}{d_txt}")
    return lines


def render_zh_diagrams(chapters: list[Path], out_dir: Path) -> list[list[dict[str, object]]]:
    """Render all 18 Chinese Mermaid blocks into crisp vector SVGs + text summaries."""
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    orig_sheet = pde.Sheet
    orig_wrap = pde.wrap
    pde.Sheet = CjkSheet
    pde.wrap = wrap_cjk
    rendered: list[list[dict[str, object]]] = []
    try:
        for chapter in chapters:
            text = chapter.read_text(encoding="utf-8")
            for block in re.findall(r"^```mermaid\n(.*?)^```", text, re.S | re.M):
                number = len(rendered) + 1
                g = pde.Graph(block)
                sheets = pde.LAYOUTS.get(number, pde.networks)(g)
                g.verify()
                base_title = (
                    ZH_DIAGRAM_TITLES[number - 1]
                    if number - 1 < len(ZH_DIAGRAM_TITLES)
                    else f"架构图 {number:02d}"
                )
                summary_lines = _extract_graph_summary(g)
                panels: list[dict[str, object]] = []
                for j, sheet in enumerate(sheets, 1):
                    fname = f"diagram-zh-{number:02d}-{j}.svg"
                    path = out_dir / fname
                    path.write_text(sheet.svg(), encoding="utf-8")
                    if number == 16 and len(sheets) == 2:
                        panel_title = (
                            "夜之城关键人物与阵营关系网（1/2：荒坂、公司战争与旧世代）",
                            "夜之城关键人物与阵营关系网（2/2：V、狗镇与新生代）",
                        )[j - 1]
                        fig_id = f"图解 16{'ab'[j - 1]}"
                    else:
                        panel_title = base_title
                        fig_id = f"图解 {number:02d}"
                    panels.append(
                        {
                            "index": number,
                            "fig_id": fig_id,
                            "path": path,
                            "href": f"diagrams/{fname}",
                            "media_type": "image/svg+xml",
                            "title": panel_title,
                            "summary": summary_lines if j == len(sheets) else [],
                        }
                    )
                rendered.append(panels)
    finally:
        pde.Sheet = orig_sheet
        pde.wrap = orig_wrap

    if len(rendered) != 18:
        raise ValueError(f"Expected 18 Chinese diagrams, got {len(rendered)}")
    return rendered
