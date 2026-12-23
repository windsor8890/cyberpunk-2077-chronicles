#!/usr/bin/env python3
"""Build the self-contained English v1.0 PDF with Typst, Python 3 and Pillow.

    python3 -B scripts/build_print_book_en.py

Use --out to choose another English output. The macOS fonts and offline QR
generator match those of the original edition. No network access is needed.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

if __package__:
    from .build_print_book import REPO_URL, generate_qr_code
    from .print_diagrams_en import render_diagrams
else:
    from build_print_book import REPO_URL, generate_qr_code
    from print_diagrams_en import render_diagrams

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
CHAPTERS = ROOT / "chapters-en"
IMAGES = ROOT / "assets" / "images"
OUT = ROOT / "Cyberpunk-2077-Chronicles-EN.pdf"
CACHE = Path(tempfile.gettempdir()) / "cp2077-typst-build-en"
COVER = "00-cover-night-city-2077.png"
PARTS = {1: (1, "PART I   /   CHRONICLES"), 3: (2, "PART II   /   TREATISES OF 2077"),
         9: (3, "PART III   /   BIOGRAPHIES"), 10: (4, "APPENDIX   /   TRANSMEDIA ARCHIVES")}
# Compact running heads leave room for the series title on a 141 mm measure.
HEADS = (
    "I   /   A Century of Upheaval", "II   /   Twilight of the Blackwall",
    "III   /   Earth and Orbit", "IV   /   Night City and the Badlands",
    "V   /   Megacorporations", "VI   /   Gangs and Nomads",
    "VII   /   Cyberware and the Net", "VIII   /   Life and Culture",
    "IX   /   People and Factions", "Appendix A   /   Reference",
)
PERIODS = ("1980s–2077", "2077 / 2079", "2077", "2077", "2077", "2077",
           "1990s–2077", "2077", "1919–2079", "1988–2026")
FIGURE_NAMES = (
    "The Collapse", "The Choice on the Rooftop", "The Seat of Federal Power",
    "Del Coronado Bay", "Corpo Plaza", "Street Colors", "The Ripperdoc’s Chair",
    "Above the City", "Street Legends", "Nine Views of Night City",
)
DIAGRAM_NAMES = (
    "A century of upheaval", "The roads out of Night City", "The four kings of Phantom Liberty",
    "The balance of power in 2077", "The race for orbit", "Districts and subdistricts",
    "Corporate power and public authority", "Arasaka and its rivals", "Gangs and territory",
    "The Seven Nomad Nations", "The fixer’s network", "From the DataKrash to the Blackwall",
    "Who can afford a long life?", "The four styles", "Faith and ritual",
    "The people and factions of Night City", "The tabletop and screen timelines", "Stories across media",
)

# The widest source tables combine related fields within a cell. Each group
# addresses source columns in order, and is applied to headers and rows alike.
WIDTHS = {
    1: [(16, 22, 31, 31), (18, 51, 31), (17, 19, 31, 33), (15, 30, 24, 31)],
    2: [(19, 31, 50), (20, 43, 37), (19, 48, 33), (19, 40, 41), (17, 32, 30, 21), (33, 67)],
    3: [(29, 23, 48), (17, 17, 31, 35), (21, 24, 29, 26), (20, 42, 38)],
    4: [(15, 18, 24, 20, 23), (18, 21, 18, 43), (11, 22, 17, 50),
        (12, 25, 63), (18, 19, 22, 19, 22)],
    5: [(15, 25, 28, 32), (14, 25, 32, 29), (19, 16, 20, 45), (18, 18, 24, 40),
        (23, 40, 37), (7, 20, 20, 20, 33)],
    6: [(16, 31, 18, 35), (7, 14, 17, 18, 44), (18, 30, 22, 30), (20, 18, 18, 44), (21, 40, 39)],
    7: [(23, 10, 37, 30), (15, 18, 18, 18, 31), (17, 25, 23, 35),
        (18, 19, 29, 34), (18, 26, 27, 29), (12, 14, 19, 24, 31), (19, 15, 13, 20, 33)],
    8: [(13, 17, 23, 26, 21), (21, 27, 28, 24), (11, 18, 13, 23, 35),
        (22, 39, 39), (24, 28, 48), (17, 36, 47)],
    9: [(16, 13, 18, 27, 26), (12, 18, 14, 29, 27), (21, 29, 26, 24)],
    10: [(15, 22, 13, 13, 37), (19, 40, 41), (15, 23, 25, 37), (14, 17, 23, 46),
         (22, 40, 38), None, None, None, None, None, (21, 37, 42)],
}
PAIRINGS = {
    (1, 1): ((0, 1), (2,), (3, 4), (5,)),
    (3, 3): ((0, 1), (2,), (3,), (4, 5)),
    (6, 3): ((0, 1), (2,), (3,), (4, 5)),
    (8, 2): ((0, 1), (2, 3), (4, 5), (6,)),
    (10, 3): ((0, 1), (2, 3), (4,), (5,)),
}
TABLE_STYLE = {(1, 4): "timeline", (7, 7): "compact", (9, 1): "dynasty",
               (9, 2): "cast", (9, 3): "intact"}
BADGES = {"CANON / IN-GAME": "CANON", "CANON / FINALIZED": "CANON",
          "COMMUNITY THEORY": "THEORY", "UNCONFIRMED / UNDISCLOSED": "OPEN",
          "UNCONFIRMED": "OPEN", "PROMO CONFLICT": "PROMO", "CANON": "CANON",
          "CANON / THEORY": "CANON / THEORY"}
IMAGE = re.compile(r"!\[(.+?)\]\(\.\./assets/images/(.+?\.png)\)")
CAPTION = re.compile(r"\*Figure ([A0-9.]+[ab]?): (.+)\*")
SECTION = re.compile(r"## ((?:[1-9]|A)\.\d+) (.+)")
INLINE = re.compile(
    r"\[([^\]]+)\]\(([^)]+)\)"            # named link
    r"|\[([A-Z /-]+)\]"                      # evidence label
    r"|`([^`]+)`"                             # literal
    r"|\*\*\*(.+?)\*\*\*"                # strong emphasis
    r"|\*\*(.+?)\*\*(?!\*)"                # strong
    r"|\*([^*]+?)\*"                          # emphasis
)


def q(s):
    """Use strings, never executable Typst markup, for manuscript content."""
    return json.dumps(str(s), ensure_ascii=False)


def seq(items):
    return "(" + ", ".join(items) + ",)"


def inline(raw):
    result = []
    end = 0

    def plain(s):
        if s:
            result.append(f"#({q(s)})")

    for m in INLINE.finditer(raw):
        plain(raw[end:m.start()])
        title, dest, badge, literal, both, strong, italic = m.groups()
        if dest:
            if dest.startswith("./"):
                target, _, fragment = dest.partition("#")
                anchor = "vol-" + Path(target).name[:2]
                if fragment:
                    section = re.match(r"([a-z0-9])(\d+)-", fragment)
                    if not section:
                        raise ValueError(f"Unknown section {dest}")
                    anchor = f"sec-{section[1].upper()}.{section[2]}"
                result.append(f"#crossref({q(anchor)})[{inline(title)}]")
            elif dest.startswith(("https://", "http://")):
                result.append(f"#source({q(dest)})[{inline(title)}]")
            else:
                raise ValueError(f"Unsupported link {dest}")
        elif badge in BADGES:
            result.append(f"#badge({q(BADGES[badge])})")
        elif badge:
            plain(m[0])
        elif literal:
            if literal.startswith("https://"):
                result.append(f"#source({q(literal)})[{inline(literal)}]")
            else:
                result.append(f"#box({q(literal)})")
        elif both:
            result.append(f"#strong[#emph[{inline(both)}]]")
        elif strong:
            result.append(f"#strong[{inline(strong)}]")
        else:
            result.append(f"#emph[{inline(italic)}]")
        end = m.end()
    plain(raw[end:])
    return "".join(result)


def prose(raw):
    # Keep brief parenthetical source citations at the foot of the page.
    chunks = re.split(r" \((\*[^()*]+\*, (?:vol\. [^()]+, )?pp?\. [0-9, –]+)\)", raw)
    result = inline(chunks[0])
    for note, tail in zip(chunks[1::2], chunks[2::2]):
        dot = "." if tail.startswith(".") else ""
        result += f"{inline(dot)}#footnote[{inline(note)}.]" + inline(tail[len(dot):])
    return result


def balanced_title(raw):
    """Keep at least a short phrase on the last line of a long heading."""
    if len(raw) < 36:
        return raw
    words = raw.split(" ")
    tail = words.pop()
    while words and len(tail) < min(23, len(raw) // 3):
        tail = words.pop() + "\u00a0" + tail
    return " ".join(words + [tail])


def assets(cache):
    photos = cache / "images"
    photos.mkdir(parents=True, exist_ok=True)
    for src in IMAGES.glob("*.png"):
        dest = photos / (src.stem + ".jpg")
        if not dest.is_file() or src.stat().st_mtime > dest.stat().st_mtime:
            with Image.open(src) as im:
                im.convert("RGB").save(dest, quality=92, optimize=True, subsampling=0)
    qr = cache / "repo-qr.png"
    if not qr.is_file():
        generate_qr_code(REPO_URL, qr)
    return photos, qr


def read_volume(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    title = lines.pop(0).split(": ", 1)[1]
    epi = coord = ""
    first = None
    for i, ln in enumerate(lines):
        if ln.startswith("> ") and ln.endswith("—Editor’s epigraph"):
            epi = ln[2:].removesuffix(" —Editor’s epigraph").strip("*")
            lines[i] = ""
        if ln.startswith("> **Chronology.** "):
            coord = ln.split("** ", 1)[1]
            lines[i] = ""
        if not first and IMAGE.fullmatch(ln):
            first = figure(lines, i)
            lines[i] = lines[i+1] = ""
    if not first:
        raise ValueError(f"Missing frontispiece in {path}")
    sections = [(m[1], m[2].replace("*", "")) for ln in lines if (m := SECTION.fullmatch(ln))]
    return title, epi, coord, first, sections, lines


def figure(lines, i):
    alt, name = IMAGE.fullmatch(lines[i]).groups()
    ident, cap = CAPTION.fullmatch(lines[i+1]).groups()
    return name, alt, ident, cap


def records(vol, num, data):
    headers, separator, *rows = data
    if not all(re.fullmatch(r":?-+:?", c) for c in separator):
        raise ValueError(f"Table {vol}.{num} has an invalid separator")
    if any(len(r) != len(headers) for r in rows):
        raise ValueError(f"Table {vol}.{num} is not rectangular")
    widths = WIDTHS[vol][num-1]
    if widths is None:
        if headers != ["No.", "English", "Simplified Chinese", "Meaning"]:
            raise ValueError("Unexpected glossary format")
        return "\n".join(
            f"#term({q(n.zfill(2))}, [{inline(en)}], {q(zh)}, [{inline(desc)}])"
            for n, en, zh, desc in rows
        )
    groups = PAIRINGS.get((vol, num), [(i,) for i in range(len(headers))])
    if len(groups) != len(widths) or [i for group in groups for i in group] != list(range(len(headers))):
        raise ValueError(f"Column mismatch in {vol}.{num}")

    def cell(row, cols, header=False):
        values = [inline(row[c]) for c in cols]
        if (vol, num) == (1, 1) and cols[0] == 0:
            values[0] = f"#text(hyphenate: false)[{values[0]}]"
        if len(values) == 1:
            return f"[{values[0]}]"
        if header:
            return f"[{values[0]} / {values[1]}]"
        return f"[#bundle([{values[0]}], [{values[1]}])]"

    columns = seq(f"{w}fr" for w in widths)
    top = seq(cell(headers, g, True) for g in groups)
    body = seq(seq(cell(row, g) for g in groups) for row in rows)
    style = TABLE_STYLE.get((vol, num), "")
    return f"#records({columns}, {top}, {body}, style: {q(style)})"



def table_line(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def contents(volumes):
    result = ['#set page(header: running("Contents"))']
    # Keep an entire volume together on each of the three contents pages.
    for page, group in enumerate(((1, 2, 3), (4, 5, 6, 7), (8, 9, 10)), 1):
        entries = []
        for n in group:
            title, _, _, _, sections, _ = volumes[n-1]
            num = "A" if n == 10 else f"{n:02}"
            items = seq(f"({q(k)}, {q(title)})" for k, title in sections)
            entries.append(f'("vol-{n:02}", {q(num)}, {q(title)}, {items})')
        result.extend([f"#contents({page}, {seq(entries)})", "#pagebreak(weak: true)"])
    return result


class Compiler:
    def __init__(self, photos, diagrams):
        self.photos = photos
        self.diagrams = diagrams
        self.plates = [COVER]
        self.graphs = 0

    def jpg(self, name):
        return q(self.photos / (Path(name).stem + ".jpg"))

    def plate(self, fig, vol=None):
        name, alt, ident, cap = fig
        self.plates.append(name)
        fields = f"{self.jpg(name)}, {q(alt)}, {q(ident)}, {q(cap)}"
        if vol:
            tag = f"VOLUME {vol:02}" if vol < 10 else "APPENDIX A"
            # The nine-panel mosaic is designed to be seen in full.
            height = ", height: 104mm" if vol == 10 else ""
            return f"#frontispiece({q(tag)}, {q(FIGURE_NAMES[vol-1])}, {fields}{height})"
        return f"#plate({fields})"

    def graphics(self):
        index = self.graphs
        self.graphs += 1
        paths = self.diagrams[index]
        title = DIAGRAM_NAMES[index]
        result = []
        for k, path in enumerate(paths, 1):
            sub = "NIGHT CITY   /   ARCHIVE" if len(paths) == 1 else f"{k}  /  {len(paths)}"
            if index == 15 and len(paths) == 2:
                title = ("Arasaka, the Corporate War, and Its Legacy", "V, Dogtown, and the Next Generation")[k-1]
            result.append(f'#diagram({q(path)}, "{index+1:02}", {q(title)}, {q(sub)})')
        return result

    def body(self, vol, lines):
        out = []
        tables = 0
        lex = False
        i = 0
        while i < len(lines):
            index = i
            line = lines[i].strip()
            i += 1
            if not line or line == "---":
                continue
            if line == "```mermaid":
                while lines[i].strip() != "```":
                    i += 1
                i += 1
                out.extend(self.graphics())
                continue
            if IMAGE.fullmatch(line):
                out.append(self.plate(figure(lines, index)))
                i += 1
                continue
            if line.startswith("|"):
                rows = [table_line(line)]
                while i < len(lines) and lines[i].startswith("|"):
                    rows.append(table_line(lines[i]))
                    i += 1
                tables += 1
                out.append(records(vol, tables, rows))
                if lex and tables == 10:
                    out.append("]")
                    lex = False
                continue
            if line.startswith(">"):
                group = [line[1:].strip()]
                while i < len(lines) and lines[i].startswith(">"):
                    group.append(lines[i][1:].strip())
                    i += 1
                if group[0].strip("[]") in BADGES and len(group) > 1:
                    group[1] = group[0] + " " + group[1].removeprefix("- ")
                    group = group[1:]
                note = "\n\n".join(inline(par.removeprefix("- ")) for par in group if par)
                style = "note" if len(group) == 1 and len(group[0]) < 300 else "dossier"
                out.append("#" + style + "[\n" + note + "\n]")
                continue
            if m := SECTION.fullmatch(line):
                n, title = m[1], m[2].replace("*", "")
                era = ""
                if vol == 1 and (period := re.search(r" \((\d{4}s?–\d{4})\)$", title)):
                    era = period[1]
                    title = title[:period.start()]
                if title == "Sources and Further Reading" and vol in (1, 2, 4, 7, 9):
                    out.append("#pagebreak(weak: true)")
                if n == "9.1":
                    # Volume IX doubles as an index. Keep its five groups together.
                    items = seq(f"({q(h[1])}, {q(h[2].replace('*', ''))})"
                                for ln in lines if (h := SECTION.fullmatch(ln)))
                    out.append(f"#profile-index({items})")
                    out.append("#pagebreak(weak: true)")
                out.append(f"#section({q(n)}, {q(balanced_title(title))}, era: {q(era)})")
                continue
            if m := re.fullmatch(r"(###|####) (.+)", line):
                raw = m[2]
                if raw.startswith("A.5."):
                    if not lex:
                        out.append("#lexicon[")
                        lex = True
                    out.append(f"#category[{inline(raw)}]")
                else:
                    small = m[1] == "####"
                    out.append(f"#subhead(small: {str(small).lower()})[{inline(balanced_title(raw))}]")
                continue
            if re.fullmatch(r"\*\*\d+[.] .+\*\* \(see Volume .+\)", line):
                out.append(f"#subhead(small: true)[{inline(line.replace('**', ''))}]")
                continue
            if line.startswith("**") and line.endswith("**") and "**" not in line[2:-2]:
                out.append(f"#subhead(small: true)[{inline(line[2:-2])}]")
                continue
            if vol in (4, 9, 10) and (nav := re.fullmatch(
                r"- \[(Volume [IVX]+|Appendix A)\]\(\./(\d\d)-[^)]+\) — (.+)", line
            )):
                name, number, desc = nav.groups()
                out.append(f'#directory-entry("vol-{number}", {q(name)}, [{inline(desc)}])')
                continue
            if m := re.fullmatch(r"([-*]|\d+\.) (.*)", line):
                mark = "–" if m[1] in ("-", "*") else m[1][:-1]
                compact = len(m[2]) < 110
                out.append(f"#item({q(mark)}, compact: {str(compact).lower()})[{prose(m[2])}]")
                continue
            if line.startswith(("#", "![", "```", "*Figure ")):
                raise ValueError(f"Unexpected syntax in volume {vol} near {line[:75]}")
            if line.startswith("**The four Corporate Wars (entry 82)."):
                out.append(f"#note[{prose(line)}]")
            else:
                out.append(prose(line))
        if tables != len(WIDTHS[vol]) or lex:
            raise ValueError(f"Check table structure of volume {vol}")
        return "\n\n".join(out)

    def build(self, chapters, qr):
        volumes = [read_volume(p) for p in chapters]
        if len(volumes) != 10 or sum(len(v[4]) for v in volumes) != 76:
            raise ValueError("Expected nine volumes and an appendix with 76 sections")
        result = [
            f'#import {q(SCRIPTS / "book_template_en.typ")}: *',
            f'#import {q(SCRIPTS / "book_jacket_en.typ")}: cover, prelims, divider, back',
            '#show: edition',
            f"#cover({self.jpg(COVER)})",
            '#pagebreak(weak: true)',
            '#set page(numbering: "i")',
            '#counter(page).update(1)',
            '#prelims()',
            '#pagebreak(weak: true)',
            *contents(volumes),
            '#set page(numbering: "1", header: none)',
            '#counter(page).update(1)',
        ]
        for n, (title, epi, coord, first, _, lines) in enumerate(volumes, 1):
            if n in PARTS:
                part, crumb = PARTS[n]
                result.extend([f"#divider({part})", "#pagebreak(weak: true)"])
            num = f"{n:02}" if n != 10 else "A"
            result.append(self.plate(first, vol=n))
            result.append(f"#set page(header: running({q(HEADS[n-1])}))")
            result.append(f'#volume("vol-{n:02}", {q(num)}, {q(title)}, {q(crumb)}, '
                          f'{q(PERIODS[n-1])}, [{inline(epi)}], [{inline(coord)}])')
            result.append(self.body(n, lines))
            result.append("#pagebreak(weak: true)")
        result.append(f"#back({q(qr)})")
        if len(self.plates) != 60 or set(self.plates) != {p.name for p in IMAGES.glob("*.png")}:
            raise ValueError("Illustration list or count changed")
        if self.graphs != len(DIAGRAM_NAMES):
            raise ValueError("Diagram count changed")
        return "\n\n".join(result) + "\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=OUT)
    args = cli.parse_args()
    pdf = args.out.expanduser().resolve()
    if pdf.suffix.lower() != ".pdf" or pdf.name.casefold() == "cyberpunk-2077-chronicles.pdf":
        cli.error("Use a separate English .pdf filename")
    chapters = sorted(CHAPTERS.glob("*.md"))
    photos, qr = assets(CACHE)
    diagrams = render_diagrams(chapters, CACHE / "diagrams")
    src = CACHE / "book.typ"
    src.write_text(Compiler(photos, diagrams).build(chapters, qr), encoding="utf-8")
    pdf.parent.mkdir(parents=True, exist_ok=True)
    staged = CACHE / "print.pdf"
    subprocess.run(["typst", "compile", "--root", "/", str(src), str(staged)], check=True)
    shutil.copyfile(staged, pdf)
    print(f"Wrote {pdf} ({pdf.stat().st_size / 1048576:.1f} MiB)")


if __name__ == "__main__":
    main()
