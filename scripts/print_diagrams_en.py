"""Render the English book's Mermaid sources as scalable, print-width diagrams.

The layouts below use identifiers rather than copies of the labels. Dense webs
are shown as grouped directed links, so readers never have to follow an edge
through a forest of crossings. All dimensions are points at 135 mm width.
"""

from __future__ import annotations

import re
from collections import defaultdict
from functools import lru_cache
from html import escape
from itertools import groupby
from pathlib import Path

from PIL import ImageFont


WIDTH = 382
PAPER = "#F4F1EA"
INK = "#1C1917"
RED = "#A61C3C"
MUTED = "#645F58"
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"


@lru_cache(maxsize=2)
def typeface(bold=False):
    return ImageFont.truetype(FONT, 100, index=int(bold))


def wrap(label, width, size, bold=False):
    face = typeface(bold)
    limit = width * 98 / size
    lines = []
    for part in label.splitlines():
        line = ""
        for word in part.split():
            if line and face.getlength(line + " " + word) > limit:
                lines.append(line)
                line = ""
            if face.getlength(word) > limit:
                raise ValueError(f"Cannot fit {word!r} at {size} pt in {width} pt")
            line = f"{line} {word}".strip()
        lines.append(line)
    return lines


class Graph:
    """Read only the flowchart syntax used in this book. Reject unhandled edges."""

    def __init__(self, text):
        self.nodes = {}
        self.groups = {}
        self.members = {}
        self.edges = {}
        self.printed_nodes = set()
        self.printed_edges = set()
        group = None
        for item in text.splitlines()[1:]:
            s = item.strip()
            if not s or s.startswith("%%"):
                continue
            if s == "end":
                group = None
                continue
            for key, label in re.findall(r'(\w+)\["([^"]+)"\]', s):
                self.nodes[key] = label
                if group:
                    self.members[key] = group
            s = re.sub(r'\["[^"]+"\]', "", s)
            if s.startswith("subgraph "):
                group = s.split()[1]
                self.groups[group] = chr(65 + len(self.groups))
                continue
            if s in self.nodes:
                continue
            m = re.fullmatch(
                r'(\w+)\s+(<-->|-->|---|-\.(?: "([^"]+)" \.)?-?>?)'
                r'(?:\|"([^"]+)"\|)?\s+(\w+)',
                s,
            )
            if not m:
                raise ValueError(f"Unexpected Mermaid expression: {s}")
            src, conn, label, alt, dst = m.groups()
            if (src, dst) in self.edges:
                raise ValueError(f"Duplicate edge: {src}, {dst}")
            self.edges[src, dst] = (label or alt or "", "." in conn, ">" in conn, "<" in conn)

    def label(self, key):
        self.printed_nodes.add(key)
        return self.nodes[key]

    def edge(self, src, dst):
        self.printed_edges.add((src, dst))
        return self.edges[src, dst]

    def verify(self):
        missing = self.nodes.keys() - self.printed_nodes
        links = self.edges.keys() - self.printed_edges
        if missing or links:
            raise ValueError(f"Unplaced diagram content: {missing}, {links}")


class Sheet:
    def __init__(self, graph):
        self.g = graph
        self.paths = []
        self.shapes = []
        self.boxes = {}
        self.height = 0

    def rect(self, x, y, w, h, fill="white", stroke=INK, weight=0.62):
        self.height = max(self.height, y + h)
        self.shapes.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{weight}"/>'
        )

    def text(self, lines, x, y, size, ink=INK, bold=False, left=False):
        weight = 700 if bold else 400
        align = "start" if left else "middle"
        offsets = [y + size * (0.33 + 1.16 * (j - (len(lines) - 1) / 2)) for j in range(len(lines))]
        for line, base in zip(lines, offsets):
            if "→" in line:
                # Isolate arrows. Typst would otherwise substitute fonts for a whole line.
                face = typeface(bold)
                offset = x if left else x - face.getlength(line) * size / 200
                for part in re.split("(→)", line):
                    advance = face.getlength(part) * size / 100
                    if part == "→":
                        self.shapes.append(
                            f'<text x="{offset + advance / 2:g}" y="{base:.2f}" font-size="{size}" '
                            f'fill="{ink}" text-anchor="middle" font-family="Menlo">→</text>'
                        )
                    elif part.strip():
                        inset = 0 if part == part.lstrip() else face.getlength(" ") * size / 100
                        self.text(
                            [part.strip()], offset + inset, base - size * 0.33, size, ink, bold, True
                        )
                    offset += advance
            else:
                self.shapes.append(
                    f'<text x="{x}" y="{base:.2f}" font-size="{size}" '
                    f'fill="{ink}" font-weight="{weight}" text-anchor="{align}">'
                    f"{escape(line)}</text>"
                )

    def path(self, points, dashed=False, arrow=True, back=False, color=MUTED):
        style = ' stroke-dasharray="2.4 1.8"' if dashed else ""
        coords = " ".join(f"{x:g},{y:g}" for x, y in points)
        self.paths.append(
            f'<polyline points="{coords}" stroke="{color}" stroke-width=".72" fill="none"{style}/>'
        )
        for tips, draw in ((points, arrow), (points[::-1], back)):
            if not draw:
                continue
            x, y = tips[-1]
            x1, y1 = next(p for p in tips[-2::-1] if p != (x, y))
            length = ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
            dx, dy = (x - x1) / length, (y - y1) / length
            wing1 = f"{x - 4 * dx + 2 * dy:g},{y - 4 * dy - 2 * dx:g}"
            wing2 = f"{x - 4 * dx - 2 * dy:g},{y - 4 * dy + 2 * dx:g}"
            self.paths.append(f'<polygon fill="{color}" points="{x:g},{y:g} {wing1} {wing2}"/>')

    def svg(self):
        height = int(self.height + 4.95)
        if height > WIDTH * (180 / 135):
            raise ValueError(f"Diagram height {height} pt exceeds the book’s 180 mm panel")
        return "\n".join(
            [
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
                f'viewBox="0 0 {WIDTH} {height}" font-family="Helvetica Neue">',
                f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>',
                *self.paths,
                *self.shapes,
                "</svg>",
            ]
        )

    def node(self, key, x, y, width, height=24, *, bold=False, size=8.35):
        lines = wrap(self.g.label(key), width - 8, size, bold)
        if len(lines) * size * 1.16 > height - 3:
            raise ValueError(f"{key}: {lines} at {size} do not fit in {width}×{height}")
        self.boxes[key] = (x, y, width, height)
        self.rect(x - width / 2, y - height / 2, width, height, "#EAE5DB" if bold else "white")
        self.text(lines, x, y, size, INK, bold)

    def row(self, ids, y, h, *, gap=12, left=4, right=378, **options):
        keys = ids.split()
        width = (right - left - gap * (len(keys) - 1)) / len(keys)
        for i, key in enumerate(keys):
            self.node(key, left + width / 2 + i * (width + gap), y, width, h, **options)

    def port(self, key, side):
        x, y, w, h = self.boxes[key]
        return dict(t=(x, y - h / 2), b=(x, y + h / 2), l=(x - w / 2, y), r=(x + w / 2, y))[side]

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
            lines = wrap(label, tw - 4, 7.5)
            th = 8.7 * len(lines) + 2
            self.rect(tx - tw / 2, ty - th / 2, tw, th, PAPER, "none")
            self.text(lines, tx, ty, 7.5, RED)

    def fork(self, src, ids, bus):
        for dst in ids.split():
            self.link(src, dst, bus=bus)

    def join(self, ids, dst, bus):
        for src in ids.split():
            self.link(src, dst, bus=bus)

    def chain(self, ids):
        keys = ids.split()
        for src, dst in zip(keys, keys[1:]):
            self.link(src, dst)


def relations(graph, edges, size=8.2):
    """Grouped branches. All connectors are read in the direction of the arrows."""
    d = Sheet(graph)
    group_font = size - 0.3
    line_height = size * 1.16
    boxwidth = 135 if size < 8 else (126 if graph.groups else 129)
    text_width = boxwidth - (23 if graph.groups else 10)
    column = WIDTH - 8 - boxwidth * 2
    left = 4 + boxwidth
    right = WIDTH - left
    top = 4

    def item(key):
        return wrap(graph.label(key), text_width, size)

    def card(key, x, y, h, primary):
        group = graph.members.get(key)
        d.rect(x, y, boxwidth, h, "#EAE5DB" if primary else "white", MUTED, 0.5)
        offset = 5
        if group:
            d.text([graph.groups[group]], x + 9, y + h / 2, size - 0.2, RED, True)
            offset += 13
        d.text(item(key), x + offset, y + h / 2, size, left=True)

    if graph.groups:
        for group, letter in graph.groups.items():
            d.text([letter], 13, top + 5, group_font, RED, True)
            d.text([graph.label(group)], 22, top + 5, group_font, INK, True, True)
            top += group_font * 1.34
        top += 6

    for src, branch in groupby(edges, key=lambda pair: pair[0]):
        rows = []
        for _, dst in branch:
            label, dotted, arrow, both = graph.edge(src, dst)
            lines = wrap(label, column - 12, size - 0.6) if label else []
            h = max(12, len(item(dst)) * line_height + 4, (len(lines) + 0.4) * line_height + 2)
            rows.append((dst, lines, dotted, arrow, both, h))
        height = sum(r[-1] + 2.5 for r in rows) - 2.5
        source_h = len(item(src)) * line_height + 4
        height = max(height, source_h)
        card(src, 4, top, height, True)
        y = top
        for dst, lines, dotted, arrow, both, h in rows:
            if len(rows) == 1:
                h = height
            card(dst, right, y, h, False)
            baseline = y + h - (3.8 if lines else h / 2)
            d.path([(left, baseline), (right, baseline)], dotted, arrow, both)
            if lines:
                d.text(lines, WIDTH / 2, y + (h - 6) / 2, size - 0.6, RED)
            y += h + 2.5
        top += height + 2.8
    return d


def networks(g):
    """Keep each subject’s arrows together, with the cluster key on both panels."""
    groups = defaultdict(list)
    for src, dst in g.edges:
        groups[src].append((src, dst))
    if "ArasakaCorp" not in g.groups:
        return [relations(g, [e for links in groups.values() for e in links])]
    sides = (
        "Saburo Kei Yorinobu Takemura Oda Hanako Hellman Militech Blackhand "
        "Smasher Spider Johnny Rogue Bartmoss DavidS1"
    ).split()
    return [
        relations(g, [e for src in groups if (src in sides) == first for e in groups[src]], 7.45)
        for first in (True, False)
    ]


def render_diagrams(chapters: list[Path], out_dir: Path) -> list[list[Path]]:
    """Build the 18 numbered infographics in source order as print-sized SVGs."""
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    rendered = []
    for chapter in chapters:
        for block in re.findall(
            r"^```mermaid\n(.*?)^```", chapter.read_text(encoding="utf-8"), re.S | re.M
        ):
            number = len(rendered) + 1
            g = Graph(block)
            sheets = LAYOUTS.get(number, networks)(g)
            g.verify()
            paths = []
            for j, sheet in enumerate(sheets, 1):
                path = out_dir / f"diagram-{number:02}-{j}.svg"
                path.write_text(sheet.svg(), encoding="utf-8")
                paths.append(path)
            rendered.append(paths)
    if len(rendered) != 18:
        raise ValueError(f"Expected 18 diagrams, got {len(rendered)}")
    return rendered


def government(g):
    d = Sheet(g)
    for i, (key, y) in enumerate(zip(g.groups, (38, 154, 270))):
        d.boxes[key] = (191, y, 266, 68)
        d.rect(58, y - 34, 266, 68, "#EAE5DB", MUTED)
        d.text([g.label(key)], 191, y - 22, 8.6, INK, True)
        keys = " ".join(k for k, parent in g.members.items() if parent == key)
        d.row(keys, y + 9, 40, left=63, right=319, size=7.6, gap=5)
    d.link("L1", "L2", tag=(191, 96, 190))
    d.link("L2", "L3", tag=(191, 212, 126))
    d.link("L1", "L3", "ll", bus=28, tag=(28, 154, 55))
    d.link("L3", "L1", "rr", bus=354, tag=(354, 154, 55))
    return [d]


def chronology(g):
    d = Sheet(g)
    for ids, y in (("A B", 17), ("C D", 52), ("E F", 86), ("G H", 121)):
        d.row(ids, y, 25, size=8.15)
    for key, y in zip("IJKL", (152, 173, 194, 215)):
        d.node(key, 191, y, 346, 14, size=8.15, bold=key == "L")
    d.link("A", "B", "rl")
    d.fork("B", "C D", 34)
    d.link("C", "E")
    d.link("E", "F", "rl")
    d.fork("F", "G H", 103)
    d.join("G H", "I", 139)
    d.chain("I J K L")
    return [d]


def phantom_liberty(g):
    d = Sheet(g)
    d.row("E1 E2", 18, 28)
    d.node("PL0", 191, 64, 348, 22)
    d.node("FS", 191, 100, 245, 24, bold=True)
    d.row("PLR PLS", 167, 38, bold=True)
    d.row("KC KP KS KW", 260, 42, gap=7)
    d.row("KCE KPE KSE", 317, 44, right=282.75, gap=7)
    d.node("TOWER", 191, 451, 179, 42, bold=True)
    d.node("BASE", 191, 395, 179, 30)
    d.join("E1 E2", "PL0", 42)
    d.link("PL0", "FS")
    d.link("FS", "PLR", bus=120, tag=(94, 134, 155))
    d.link("FS", "PLS", bus=120, tag=(288, 134, 155))
    d.link("PLR", "KC", bus=193, tag=(47.5, 216, 82))
    d.link("PLR", "KP", bus=193, tag=(143.5, 216, 82))
    d.link("PLS", "KS", bus=193, tag=(238.5, 216, 82))
    d.link("PLS", "KW", bus=193, tag=(334, 216, 82))
    for src, dst in [("KC", "KCE"), ("KP", "KPE"), ("KS", "KSE")]:
        d.link(src, dst)
    d.link("KPE", "BASE", "bl", route=[(143.375, 347), (56, 347), (56, 395)], tag=(56, 370, 86))
    d.link("KSE", "BASE", "br", route=[(238.625, 347), (326, 347), (326, 395)], tag=(326, 370, 86))
    d.link("KPE", "TOWER", "bl", route=[(143.375, 356), (8, 356), (8, 451)], tag=(54, 451, 77))
    d.link("KSE", "TOWER", "br", route=[(238.625, 356), (374, 356), (374, 451)], tag=(328, 451, 77))
    return [d]


def rooftop(g):
    d = Sheet(g)
    d.node("S0", 191, 14, 310, 20, bold=True)
    d.node("S1", 191, 47, 310, 20)
    d.node("S2", 191, 80, 226, 20, bold=True)
    d.chain("S0 S1 S2")
    d.node("L1", 109, 123, 159, 32)
    d.node("L2", 242, 123, 92, 34)
    d.node("L3", 337, 123, 82, 34)
    d.fork("S2", "L1 L2 L3", 98)
    d.node("OPT", 67, 193, 110, 31)
    d.node("PLREF", 180, 193, 100, 31)
    d.link("L1", "OPT", bus=145, tag=(67, 161, 112))
    d.link("L1", "PLREF", bus=145, tag=(180, 161, 99))
    d.node("ROOF", 191, 241, 141, 27, bold=True)
    d.link("OPT", "ROOF", bus=215)
    d.link("L1", "ROOF", "lt", route=[(4, 123), (4, 220), (191, 220)])
    d.join("L2 L3", "ROOF", 220)
    for code, x in (("DEVIL", 57), ("SUICIDE", 325)):
        d.node(code, x, 267, 105, 26)
        d.link("ROOF", code, "lt" if x < 191 else "rt", route=[(x, 241)], tag=(x, 241, 93))
    for x, mid, final, temp in [
        (58, "MR", "SUN_R", "TEMP_R"),
        (183, "MS", "SUN_S", "TEMP_S"),
        (308, "MA", "STAR", "TEMP_A"),
    ]:
        d.node(mid, x, 331, 108, 27)
        d.node(final, x, 393, 108, 27, bold=True)
        d.node(temp, x, 455, 108, 27, bold=True)
        d.link("ROOF", mid, bus=289, tag=(x, 303, 110))
        d.link(mid, final, tag=(x, 362, 87))
        d.link(mid, temp, "rt", route=[(x + 63, 331), (x + 63, 426), (x, 426)], tag=(x, 426, 104))
    return [d]


def city_tree(g):
    """Turn very wide maps of districts or traditions into side-entry trees."""
    d = Sheet(g)
    root = next(iter(g.nodes))
    branches = [k for src, k in g.edges if src == root]
    extras = root == "NC" and "Watson" in branches
    d.node(root, 191, 16, 325, 23, bold=True)
    if extras:
        center, width, left, right, h = 176, 129, 77, 64, 33
    else:
        center, width, left, right, h = 282, 191, 141, 0, 17
    top = 42
    for key in branches:
        children = [k for src, k in g.edges if src == key]
        bheight = max(
            28, len(wrap(g.nodes[key], left - 8, 8.3, True)) * 10 + 6, len(children) * (h + 3) - 3
        )
        card_width = left if children else 356
        x = 22 + card_width / 2
        cy = top + bheight / 2
        d.node(key, x, cy, card_width, bheight, bold=True, size=8.3)
        d.link(root, key, "bl", route=[(191, 34), (9, 34), (9, cy)])
        for j, child in enumerate(children):
            y = top + (bheight + 3) * (j + 0.5) / len(children) - 1.5
            ch = (bheight + 3) / len(children) - 3
            d.node(child, center, y, width, ch, size=7.9)
            d.link(key, child, "rl", bus=(22 + left + center - width / 2) / 2)
            for src, dst in g.edges:
                if dst != child or src == key:
                    continue
                d.node(src, 378 - right / 2, y, right, ch, size=8.1)
                label, dotted, arrow, both = g.edge(src, child)
                d.path([(314, y + 12.5), (240.5, y + 12.5)], dotted, arrow, both)
                d.text(wrap(label, 70, 7.2), 277, y - 3, 7.2, RED)
        top += bheight + 7
    return [d]


def nations(g):
    d = Sheet(g)
    d.node("Collapse", 191, 16, 300, 24, bold=True)
    d.node("Families", 191, 55, 300, 24)
    d.link("Collapse", "Families")
    d.node("Raffen", 329, 136, 96, 98, bold=True)
    for j in range(7):
        y = 101 + j * 35
        key = f"N{j + 1}"
        d.node(key, 110, y, 178, 28)
        d.link("Families", key, "bl", route=[(191, 76), (8, 76), (8, y)])
        if j < 3:
            # Three independent paths into the Raffen Shiv.
            label, dotted, arrow, both = g.edge(key, "Raffen")
            d.path([(199, y + 9), (281, y + 9)], dotted, arrow, both)
            d.text(wrap(label, 78, 7.4), 240, y - 3, 7.4, RED)
    return [d]


def class_divide(g):
    d = Sheet(g)
    for i, key in enumerate(["Collapse", "Euro", "Split"]):
        d.node(key, 191, 17 + i * 35, 308, 24, bold=i == 2)
    d.chain("Collapse Euro Split")
    d.row("Elite Corpo Street", 136, 38, gap=17, bold=True)
    d.fork("Split", "Elite Corpo Street", 108)
    for j, keys in enumerate(
        ["AntiAge RealGoods", "Contract Scrip Lockin Purge", "Survival HighRisk Debt"]
    ):
        prev = ["Elite", "Corpo", "Street"][j]
        x = d.boxes[prev][0]
        for i, key in enumerate(keys.split()):
            d.node(key, x, 190 + i * 48, 113, 35, size=8.1)
            if key == "RealGoods":
                d.link("Elite", key, "rr", bus=126)
            else:
                d.link(prev, key)
            prev = key
    d.link("Purge", "Street", "rl", bus=256)
    return [d]


def fashion(g):
    d = Sheet(g)
    styles = ["Ent", "Kit", "NeoM", "NeoK"]
    for i, key in enumerate(styles):
        y = 23 + i * 74
        d.node(key, 87, y, 166, 37, bold=True)
        dst = ["E1", "K1", "M1", "N1"][i]
        d.node(dst, 311, y, 134, 37, size=8.1)
        label, dotted, arrow, both = g.edge(key, dst)
        d.path([(170, y + 10), (244, y + 10)], dotted, arrow, both)
        d.text(wrap(label, 70, 7.5), 207, y - 4, 7.5, RED)
        if i:
            d.link(styles[i - 1], key, tag=(87, y - 37, 164))
    return [d]


def history(g):
    d = Sheet(g)
    d.node("CP13", 191, 14, 284, 19, bold=True)
    d.node("CP20", 191, 42, 170, 18)
    d.node("FS", 100, 88, 190, 21)
    d.node("ALT", 291, 88, 172, 21)
    d.link("CP13", "CP20")
    d.link("CP20", "FS", bus=57)
    d.link("CP20", "ALT", bus=57, tag=(291, 66, 151))
    d.node("RED", 100, 118, 190, 19)
    d.link("FS", "RED")
    d.node("CEMK", 100, 148, 190, 22)
    d.node("ER1", 291, 148, 172, 22)
    d.node("CP77", 191, 194, 271, 19, bold=True)
    d.link("RED", "CEMK")
    d.link("CEMK", "ER1", "rt", route=[(200, 148), (200, 118), (291, 118)], tag=(268, 118, 112))
    d.link("ER1", "CP77", bus=177, tag=(291, 168, 89))
    d.row("PL ER2 ORION", 236, 34, gap=10)
    d.fork("CP77", "PL ER2 ORION", 211)
    return [d]


def old_net(g):
    d = Sheet(g)
    d.node("IGTA", 120, 16, 229, 24, bold=True)
    d.node("OldNet", 120, 52, 229, 22)
    d.node("DK", 60, 92, 108, 31)
    d.node("Switch", 180, 92, 112, 35, size=8)
    d.node("RABIDS", 120, 136, 229, 25)
    d.link("IGTA", "OldNet")
    d.link("OldNet", "DK", bus=69)
    d.join("DK Switch", "RABIDS", 116)
    d.node("Soulkiller", 312, 16, 132, 24, bold=True)
    d.node("Mikoshi", 312, 52, 132, 22)
    d.node("Relic1", 320, 106, 115, 37)
    d.node("Relic2", 320, 156, 115, 37)
    d.chain("Soulkiller Mikoshi")
    d.link("Mikoshi", "Relic1", bus=76)
    d.link("Mikoshi", "Relic2", "bl", route=[(312, 76), (251, 76), (251, 156)])
    d.node("CitiNET", 60, 201, 108, 34, size=8.1)
    d.node("RogueAI", 180, 201, 112, 34, size=8.1)
    d.node("Trans", 312, 201, 132, 34)
    d.fork("RABIDS", "CitiNET RogueAI", 166)
    d.node("Blackwall", 191, 283, 259, 26, bold=True)
    d.link("CitiNET", "Blackwall", bus=260)
    d.link("RogueAI", "Blackwall", bus=260, tag=(180, 239, 114))
    d.link("Trans", "Blackwall", bus=260, tag=(312, 239, 126))
    d.row("SubNet Cynosure", 347, 32, bold=True)
    d.link("Blackwall", "SubNet", bus=305)
    d.link("Blackwall", "Cynosure", bus=305, tag=(287.5, 319, 169))
    d.row("QH Cerberus", 392, 32)
    d.link("SubNet", "QH")
    d.link("Cynosure", "Cerberus")
    d.node("BTech", 287.5, 437, 181, 31)
    d.link("Cerberus", "BTech")
    return [d]


LAYOUTS = {
    1: chronology,
    2: rooftop,
    3: phantom_liberty,
    6: city_tree,
    7: government,
    9: city_tree,
    10: nations,
    12: old_net,
    13: class_divide,
    14: fashion,
    15: city_tree,
    17: history,
}
