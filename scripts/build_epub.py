#!/usr/bin/env python3
"""Self-contained EPUB 3 (with EPUB 2 NCX fallback) builder for Cyberpunk 2077 Chronicles.

Optimized for mobile phones and e-ink readers (WeRead, Kindle, Apple Books, Kobo, Calibre):
- Self-contained vector SVG rendering for all 18 Chinese and 18 English diagrams (19 panels each)
  with searchable text summaries and zero dependency on external browser/temp caches
- Distinct portrait covers (1400x2000) with language-specific title, edition tag, and artwork
- Unified TOC tree generating identical 92-entry `nav.xhtml` and strict pre-order `toc.ncx`
- Adaptive mobile layout: wide tables render as smart-titled vertical archival cards (long cards
  allow clean field-level page breaks); Appendix A.5 & Vol 8 slang render as semantic `<dl>`
  dictionary lists with explicit `lang`/`xml:lang` attributes
- Native EPUB 3 pop-up footnotes (`epub:type="noteref"` / `epub:type="footnote"`)
- WCAG-checked dark-mode accent (`#ed7993`), WeRead/Kindle-safe direct CSS (no `var()`),
  and Python 3.9+ compatible syntax

Usage:
    python3 -B scripts/build_epub.py                   # Build both ZH and EN EPUBs
    python3 -B scripts/build_epub.py --lang zh --check # Build and validate ZH EPUB
    python3 -B scripts/build_epub.py --verify book.epub # Validate an existing EPUB only
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
IMAGES_DIR = ROOT / "assets" / "images"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_print_book import (  # noqa: E402
    ENGLISH_SOURCE_PAREN_RE,
    PARTS_CONFIG as ZH_PARTS_CONFIG,
    REPO_URL,
    SIDENOTE_TRIGGER_RE,
)
from epub_diagrams_zh import CJK_FONT_CANDIDATES, render_zh_diagrams  # noqa: E402
from print_diagrams_en import (  # noqa: E402
    FONT as EN_SANS_FONT,
    Graph as EnGraph,
    render_diagrams as render_en_diagrams,
)

ZH_CHAPTERS_DIR = ROOT / "chapters"
EN_CHAPTERS_DIR = ROOT / "chapters-en"
ZH_OUT_EPUB = ROOT / "Cyberpunk-2077-Chronicles.epub"
EN_OUT_EPUB = ROOT / "Cyberpunk-2077-Chronicles-EN.epub"

COVER_IMAGE = "00-cover-night-city-2077.png"
EDITION_VERSION = "v1.0"

EN_FOOTNOTE_RE = re.compile(r" \((\*[^()*]+\*, (?:vol\. [^()]+, )?pp?\. [0-9, –-]+)\)")

EN_PARTS_CONFIG = [
    {
        "roman": "I",
        "kicker": "PART I // CHRONICLES",
        "title": "Part I · Chronicles",
        "era_range": "1980s — 2077 (with 2078–2079)",
        "epigraph": (
            "The future didn’t rot overnight. For a century, we let one merger after "
            "another go through, signed bill after bill into law, and put a price on "
            "every soul. By the time we noticed, the ruins were glowing neon."
        ),
        "files": [
            ("01-era-and-chronology.md", "01", "Volume I", "Part I · Chronicles", "1980s–2077", "vol-01",
             "The Collapse, the founding of Night City, the Corporate Wars, the DataKrash, conflicting accounts of the 2023 bombing, and the Unification War."),
            ("02-main-narratives-and-mysteries.md", "02", "Volume II", "Part I · Chronicles", "2077 / 2079", "vol-02",
             "V’s story, the choices in Phantom Liberty, the tarot endings, the Peralez case, Mr. Blue Eyes, Yorinobu, and FF:06:B5."),
        ],
    },
    {
        "roman": "II",
        "kicker": "PART II // TREATISES OF 2077",
        "title": "Part II · Treatises of 2077",
        "era_range": "2077 CROSS-SECTION",
        "epigraph": (
            "Beyond the chronological spine lies a cross-section of 2077: from low Earth "
            "orbit to the Badlands highways, and from corporate boardrooms to the "
            "ripperdoc’s chair."
        ),
        "files": [
            ("03-global-geopolitics-and-orbit.md", "03", "Volume III", "Part II · Treatises of 2077", "2077 Global", "vol-03",
             "The NUSA and the Free States, Europe, Asia, the Middle East, African spaceports, the Highriders, the Crystal Palace, and Tycho Colony."),
            ("04-night-city-geography.md", "04", "Volume IV", "Part II · Treatises of 2077", "2077 Geography", "vol-04",
             "The city charter, six districts, the megabuildings, Dogtown, the Badlands, NCART, and the spaceport."),
            ("05-megacorporations-and-institutions.md", "05", "Volume V", "Part II · Treatises of 2077", "2077 Institutions", "vol-05",
             "Arasaka’s three factions, Militech and the NUSA, Kang Tao, Biotechnica, Night Corp, emergency services, law enforcement, and intelligence."),
            ("06-gangs-nomads-and-underworld.md", "06", "Volume VI", "Part II · Treatises of 2077", "2077 Underworld", "vol-06",
             "Nine gangs, BARGHEST, the Seven Nomad Nations, fixers, mercenaries, and the Afterlife."),
            ("07-technology-cyberware-and-net.md", "07", "Volume VII", "Part II · Treatises of 2077", "1990s–2077", "vol-07",
             "Implants, cyberpsychosis, the Blackwall, Soulkiller, Mikoshi, the Relic, and braindance."),
            ("08-society-economy-and-culture.md", "08", "Volume VIII", "Part II · Treatises of 2077", "2077 Society", "vol-08",
             "Who can afford a long life, what people eat and wear, all 15 radio stations, religion, and street slang."),
        ],
    },
    {
        "roman": "III",
        "kicker": "PART III // BIOGRAPHIES",
        "title": "Part III · Biographies",
        "era_range": "1919 — 2079",
        "epigraph": (
            "Neon and concrete are only Night City’s skeleton. What drives the city are "
            "dynastic conspiracies, ghosts on the Old Net, and street legends burning "
            "bright until nothing is left."
        ),
        "files": [
            ("09-key-figures-and-factions.md", "09", "Volume IX", "Part III · Biographies", "1919–2079", "vol-09",
             "The Arasaka family, the legends of the 2020s, V’s allies and enemies, and the casts of both anime series."),
        ],
    },
    {
        "roman": "A",
        "kicker": "APPENDIX // TRANSMEDIA ARCHIVES",
        "title": "Appendix · Transmedia Archives",
        "era_range": "1988 — 2026.12",
        "epigraph": (
            "A century of fictional history rests on four decades of tabletop books, "
            "patches, novels, comics, and animation. This appendix gathers the canon "
            "record and bilingual glossary."
        ),
        "files": [
            ("10-appendix-transmedia-and-glossary.md", "A", "Appendix A", "Appendix · Transmedia Archives", "1988–2026", "vol-10",
             "Publication history, game updates, Project Orion, disputed accounts, sources, and the 84-term bilingual glossary."),
        ],
    },
]

EN_DIAGRAM_TITLES = (
    "A century of upheaval",
    "The roads out of Night City",
    "The four kings of Phantom Liberty",
    "The balance of power in 2077",
    "The race for orbit",
    "Districts and subdistricts",
    "Corporate power and public authority",
    "Arasaka and its rivals",
    "Gangs and territory",
    "The Seven Nomad Nations",
    "The fixer’s network",
    "From the DataKrash to the Blackwall",
    "Who can afford a long life?",
    "The four styles",
    "Faith and ritual",
    "The people and factions of Night City",
    "The tabletop and screen timelines",
    "Stories across media",
)

ZH_BADGES = [
    ("【官方正史/游戏实证（终版定案）】", "canon", "官方正史 · 终版定案"),
    ("【官方正史/游戏实证】", "canon", "官方正史"),
    ("【官方正史】", "canon", "官方正史"),
    ("【官方实证】", "canon", "官方实证"),
    ("【社区主流考据推论】", "theory", "社区推论"),
    ("【社区推论】", "theory", "社区推论"),
    ("【待核实/官方未公开】", "open", "官方未公开"),
    ("【官方未公开/待核实】", "open", "官方未公开"),
    ("【待核实】", "open", "待核实"),
    ("【官方宣发冲突记录】", "alt", "宣发冲突"),
    ("【关键版本反转】", "canon", "版本反转"),
]

EN_BADGES = [
    ("[CANON / IN-GAME]", "canon", "CANON"),
    ("[CANON / FINALIZED]", "canon", "CANON"),
    ("[COMMUNITY THEORY]", "theory", "THEORY"),
    ("[UNCONFIRMED / UNDISCLOSED]", "open", "OPEN"),
    ("[UNCONFIRMED]", "open", "OPEN"),
    ("[PROMO CONFLICT]", "alt", "PROMO"),
    ("[CANON / THEORY]", "alt", "CANON / THEORY"),
    ("[CANON]", "canon", "CANON"),
]

BOOK_CSS = """\
@charset "utf-8";

html {
  margin: 0;
  padding: 0;
}

body {
  margin: 0;
  padding: 0.35em 0.5em;
  line-height: 1.76;
  font-family: "Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", Georgia, serif;
  text-rendering: optimizeLegibility;
  word-wrap: break-word;
  overflow-wrap: break-word;
}

body.lang-en {
  line-height: 1.58;
  font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
  hyphens: auto;
  -webkit-hyphens: auto;
}

/* Cover (avoid 100vh which can trigger a blank page in WeRead / Kindle) */
body.cover-page {
  margin: 0;
  padding: 0;
  text-align: center;
}

.cover-wrap {
  width: 100%;
  height: 98%;
  margin: 0;
  padding: 0;
  text-align: center;
}

/* Front Matter & Part Dividers */
.title-page,
.part-divider {
  margin: 1.3em auto 0.8em;
  max-width: 36em;
}

.kicker {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.74em;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #a61c3c;
  margin: 0 0 0.45em;
}

.book-title {
  font-size: 1.75em;
  line-height: 1.25;
  margin: 0.15em 0 0.3em;
  font-weight: 700;
}

.book-subtitle {
  font-size: 0.98em;
  line-height: 1.48;
  opacity: 0.85;
  margin: 0 0 0.55em;
}

.edition-line {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.82em;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #a61c3c;
  margin: 0 0 1.0em;
}

.tagline {
  border-left: 3px solid #a61c3c;
  padding: 0.45em 0.8em;
  margin: 0.95em 0 1.2em;
  background-color: rgba(166, 28, 60, 0.08);
}

body.lang-en .tagline {
  font-style: italic;
}

.meta-rule {
  border-top: 1.2pt solid #a61c3c;
  margin: 1.2em 0 0.8em;
  padding-top: 0.7em;
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.82em;
  line-height: 1.55;
  opacity: 0.88;
}

.spoiler-notice {
  margin-top: 0.9em;
  padding: 0.5em 0.75em;
  border: 0.8pt solid rgba(166, 28, 60, 0.45);
  background-color: rgba(166, 28, 60, 0.06);
  font-size: 0.86em;
  line-height: 1.55;
}

.colophon h1 {
  font-size: 1.28em;
  border-bottom: 1.2pt solid #a61c3c;
  padding-bottom: 0.3em;
  margin-bottom: 0.8em;
}

.colophon p,
.colophon li {
  font-size: 0.92em;
  line-height: 1.65;
}

.part-roman {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
  font-size: 2.1em;
  font-weight: 700;
  color: #a61c3c;
  line-height: 1;
  margin: 0 0 0.25em;
}

.part-title {
  font-size: 1.55em;
  line-height: 1.26;
  margin: 0 0 0.25em;
}

.part-era {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.82em;
  letter-spacing: 0.06em;
  opacity: 0.78;
  margin: 0 0 1.0em;
}

.part-epigraph {
  border-left: 2.5pt solid #a61c3c;
  padding: 0.4em 0.8em;
  margin: 1.0em 0 1.3em;
  background-color: rgba(128, 128, 128, 0.08);
}

body.lang-en .part-epigraph {
  font-style: italic;
}

.part-vols {
  list-style: none;
  padding: 0;
  margin: 1.0em 0 0;
  border-top: 1pt solid rgba(128, 128, 128, 0.34);
}

.part-vols li {
  padding: 0.6em 0;
  border-bottom: 0.6pt solid rgba(128, 128, 128, 0.34);
}

.part-vols a {
  font-weight: 700;
  text-decoration: none;
  color: inherit;
}

.part-vols .vol-desc {
  display: block;
  font-size: 0.86em;
  line-height: 1.5;
  opacity: 0.82;
  margin-top: 0.22em;
}

/* Compact Volume Header */
.volume-header {
  border-top: 2pt solid #a61c3c;
  border-bottom: 0.8pt solid rgba(128, 128, 128, 0.34);
  padding: 0.65em 0 0.75em;
  margin: 0 0 1.1em;
}

.volume-title {
  font-size: 1.48em;
  line-height: 1.26;
  margin: 0.12em 0 0.25em;
}

.volume-subtitle {
  font-size: 0.94em;
  line-height: 1.45;
  opacity: 0.84;
  margin: 0 0 0.6em;
}

.epigraph {
  border-left: 2.5pt solid #a61c3c;
  padding: 0.32em 0.75em;
  margin: 0.65em 0;
  background-color: rgba(128, 128, 128, 0.08);
  font-size: 0.92em;
}

body.lang-en .epigraph {
  font-style: italic;
}

.coord-strip {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.82em;
  line-height: 1.5;
  padding: 0.42em 0.7em;
  border: 0.7pt solid rgba(128, 128, 128, 0.34);
  background-color: rgba(128, 128, 128, 0.08);
  margin: 0.6em 0 0;
}

/* Headings */
h2 {
  font-size: 1.26em;
  line-height: 1.32;
  margin: 1.55em 0 0.55em;
  padding-bottom: 0.22em;
  border-bottom: 1pt solid rgba(166, 28, 60, 0.50);
  page-break-after: avoid;
  break-after: avoid;
}

h3 {
  font-size: 1.08em;
  line-height: 1.35;
  margin: 1.45em 0 0.55em;
  page-break-after: avoid;
  break-after: avoid;
}

h4 {
  font-size: 0.98em;
  line-height: 1.35;
  margin: 1.05em 0 0.35em;
  color: #a61c3c;
  page-break-after: avoid;
  break-after: avoid;
}

/* Paragraphs: left/start alignment avoids stretched Latin spacing on narrow phone screens */
p {
  margin: 0.82em 0;
  text-indent: 0;
  text-align: start;
}

body.lang-en p {
  margin: 0.62em 0;
  text-align: left;
}

a {
  color: #a61c3c;
  text-decoration: underline;
}

/* Lists */
ul, ol {
  margin: 0.65em 0 0.85em;
  padding-left: 1.4em;
}

li {
  margin: 0.38em 0;
}

li > p {
  margin: 0.35em 0;
}

/* Inline Code & Evidence Badges */
code {
  font-family: "SFMono-Regular", Menlo, Consolas, monospace;
  font-size: 0.86em;
  padding: 0.06em 0.28em;
  border-radius: 3px;
  background-color: rgba(128, 128, 128, 0.10);
}

.badge {
  display: inline-block;
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.72em;
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: 0.03em;
  padding: 0.06em 0.38em;
  border-radius: 2px;
  vertical-align: 0.06em;
  margin: 0 0.14em;
}

.badge-canon {
  border: 0.9pt solid #a61c3c;
  color: #a61c3c;
  background-color: rgba(166, 28, 60, 0.08);
}

.badge-theory {
  border: 0.9pt solid currentColor;
  background-color: rgba(128, 128, 128, 0.08);
}

.badge-open {
  border: 0.9pt dashed currentColor;
  opacity: 0.86;
}

.badge-alt {
  border: 0.9pt solid #9a5b13;
  background-color: rgba(154, 91, 19, 0.09);
}

/* EPUB 3 Pop-up Footnotes */
a.noteref {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
  font-size: 0.72em;
  font-weight: 700;
  vertical-align: super;
  line-height: 0;
  text-decoration: none;
  padding: 0 0.18em;
  color: #a61c3c;
}

section.footnotes {
  margin-top: 2.0em;
  padding-top: 0.8em;
  border-top: 1.2pt solid rgba(128, 128, 128, 0.34);
  font-size: 0.84em;
  line-height: 1.55;
}

section.footnotes h2 {
  font-size: 1.05em;
  border-bottom: none;
  margin: 0 0 0.6em;
  padding: 0;
  color: #a61c3c;
}

aside.footnote-item {
  margin: 0.45em 0;
  padding-left: 0.2em;
}

.fn-num {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
  font-weight: 700;
  color: #a61c3c;
  margin-right: 0.35em;
}

a.fn-back {
  text-decoration: none;
  margin-left: 0.35em;
  font-size: 0.9em;
}

/* Archival Dossier Blockquote */
blockquote.dossier {
  margin: 0.95em 0;
  padding: 0.6em 0.8em;
  border-left: 2.8pt solid #a61c3c;
  background-color: rgba(128, 128, 128, 0.08);
  font-size: 0.93em;
}

blockquote.dossier p:first-child,
blockquote.dossier ul:first-child {
  margin-top: 0;
}

blockquote.dossier p:last-child,
blockquote.dossier ul:last-child {
  margin-bottom: 0;
}

/* Figures & Diagrams (border-box prevents 5px horizontal overflow) */
figure.plate,
figure.diagram {
  margin: 1.15em 0;
  padding: 0;
  text-align: center;
  page-break-inside: avoid;
  break-inside: avoid;
}

figure.diagram {
  margin-bottom: 0.45em;
}

figure.plate img,
figure.diagram img {
  box-sizing: border-box;
  max-width: 100%;
  max-height: 78vh;
  width: auto;
  height: auto;
  display: block;
  margin: 0 auto;
  border: 0.5pt solid rgba(128, 128, 128, 0.34);
}

figure.diagram img {
  background-color: #f4f1ea;
  padding: 5px;
  border-radius: 3px;
}

figcaption {
  margin-top: 0.45em;
  font-size: 0.84em;
  line-height: 1.5;
  opacity: 0.86;
  text-align: left;
  font-style: normal;
}

body.lang-en figcaption {
  font-style: italic;
}

.fig-id {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-style: normal;
  font-weight: 700;
  color: #a61c3c;
  margin-right: 0.38em;
}

details.diag-text {
  margin: 0 0 1.15em;
  text-align: left;
  font-size: 0.80em;
  line-height: 1.5;
  border-top: 0.5pt dashed rgba(128, 128, 128, 0.34);
  padding-top: 0.35em;
}

details.diag-text summary {
  cursor: pointer;
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-weight: 600;
  color: #a61c3c;
}

details.diag-text ul {
  margin: 0.4em 0 0.2em;
  padding-left: 1.2em;
}

details.diag-text li {
  margin: 0.2em 0;
}

/* Compact Booktabs Tables (2-col only or short 3-col without long tokens) */
.table-wrap {
  margin: 1.0em 0;
}

.table-caption {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.86em;
  font-weight: 700;
  margin: 0 0 0.4em;
  color: #a61c3c;
  page-break-after: avoid;
  break-after: avoid;
}

table {
  width: 100%;
  table-layout: fixed;
  border-collapse: collapse;
  font-size: 0.86em;
  line-height: 1.48;
  border-top: 1.4pt solid currentColor;
  border-bottom: 1.4pt solid currentColor;
  word-wrap: break-word;
  overflow-wrap: break-word;
}

thead th {
  text-align: left;
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-weight: 700;
  padding: 0.42em 0.45em;
  border-bottom: 0.9pt solid currentColor;
  background-color: rgba(128, 128, 128, 0.08);
  vertical-align: bottom;
}

tbody td {
  padding: 0.42em 0.45em;
  border-bottom: 0.4pt solid rgba(128, 128, 128, 0.34);
  vertical-align: top;
}

tbody tr:last-child td {
  border-bottom: none;
}

/* Mobile-First Stacked Archival Record Cards */
.table-sources {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.80em;
  line-height: 1.5;
  margin: 0.25em 0 0.6em;
  opacity: 0.88;
}

.record-list {
  margin: 0.9em 0 1.2em;
}

.record-card {
  margin: 0.65em 0;
  padding: 0.55em 0.75em;
  border: 0.6pt solid rgba(128, 128, 128, 0.34);
  border-left: 2.8pt solid #a61c3c;
  background-color: rgba(128, 128, 128, 0.08);
  page-break-inside: avoid;
  break-inside: avoid;
}

.record-card.long {
  page-break-inside: auto;
  break-inside: auto;
}

.record-head {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-size: 0.95em;
  font-weight: 700;
  line-height: 1.38;
  margin: 0 0 0.4em;
  padding-bottom: 0.28em;
  border-bottom: 0.5pt solid rgba(128, 128, 128, 0.34);
  page-break-inside: avoid;
  break-inside: avoid;
  page-break-after: avoid;
  break-after: avoid;
}

.record-head-label {
  font-size: 0.78em;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #a61c3c;
  margin-right: 0.45em;
}

.record-field {
  margin: 0.5em 0;
  font-size: 0.88em;
  line-height: 1.54;
  page-break-inside: avoid;
  break-inside: avoid;
}

.field-label {
  display: block;
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", sans-serif;
  font-weight: 600;
  font-size: 0.84em;
  color: #a61c3c;
  margin-bottom: 0.12em;
}

/* Semantic Dictionary List (<dl>) for Appendix A.5 & Vol 8 Slang */
dl.lex-list {
  margin: 0.7em 0 1.15em;
  padding: 0;
}

dl.lex-list dt {
  margin: 0.65em 0 0.18em;
  padding-top: 0.45em;
  border-top: 0.5pt solid rgba(128, 128, 128, 0.34);
  line-height: 1.38;
  page-break-after: avoid;
  break-after: avoid;
}

dl.lex-list dt:first-child {
  border-top: none;
  padding-top: 0;
}

dl.lex-list dd {
  margin: 0 0 0.4em 0;
  font-size: 0.89em;
  line-height: 1.56;
}

.lex-num {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
  font-size: 0.76em;
  font-weight: 700;
  color: #a61c3c;
  margin-right: 0.45em;
}

.lex-primary {
  font-weight: 700;
  font-size: 0.98em;
}

.lex-alt {
  font-size: 0.88em;
  opacity: 0.82;
  margin-left: 0.45em;
  font-style: italic;
}

/* Preformatted Code Blocks */
pre.code-block {
  font-family: "SFMono-Regular", Menlo, Consolas, monospace;
  font-size: 0.78em;
  line-height: 1.45;
  padding: 0.65em 0.75em;
  background-color: rgba(128, 128, 128, 0.08);
  border-left: 2pt solid #a61c3c;
  white-space: pre-wrap;
  word-break: break-word;
}

/* Navigation Page */
nav.toc-nav ol {
  list-style: none;
  padding-left: 0;
}

nav.toc-nav ol ol {
  padding-left: 1.1em;
  margin: 0.22em 0 0.5em;
}

nav.toc-nav ol ol ol {
  padding-left: 1.1em;
  font-size: 0.90em;
  opacity: 0.88;
}

nav.toc-nav > ol > li {
  margin: 0.75em 0;
}

nav.toc-nav > ol > li > a {
  font-weight: 700;
  font-size: 1.02em;
}

nav.toc-nav a {
  text-decoration: none;
  color: inherit;
}

/* WCAG 2.2 AA Dark-Mode Contrast (#ed7993 achieves ~6.36:1 on #1b1b1b cards) */
@media (prefers-color-scheme: dark) {
  a, a.noteref, h4, .kicker, .edition-line, .part-roman, .fig-id, .table-caption,
  .field-label, .record-head-label, .lex-num, .fn-num,
  .badge-canon, section.footnotes h2, details.diag-text summary {
    color: #ed7993;
  }
  .record-card, .badge-canon, .badge-alt, blockquote.dossier, .tagline,
  .epigraph, .part-epigraph, .volume-header, .meta-rule, .colophon h1 {
    border-color: rgba(237, 121, 147, 0.65);
  }
  .record-card, blockquote.dossier, .tagline, .epigraph, .part-epigraph {
    border-left-color: #ed7993;
  }
}
"""


def slugify_heading(text: str) -> str:
    """Generate a GitHub-compatible lowercase anchor slug from heading text."""
    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    plain = plain.replace("*", "").replace("`", "").strip().lower()
    plain = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", plain)
    plain = re.sub(r"\s+", "-", plain).strip("-")
    if not plain or not re.match(r"^[a-zA-Z_]", plain):
        plain = "sec-" + plain
    return plain


def strip_md_plain(text: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    s = s.replace("*", "").replace("`", "")
    return s.strip()


def split_md_table_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    s = s.replace("\\|", "\x01PIPE\x01")
    return [c.strip().replace("\x01PIPE\x01", "|") for c in s.split("|")]


def _load_font(candidates: tuple[str, ...], size: int, index: int = 0):
    for path in candidates:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size, index=index)
            except Exception:
                try:
                    return ImageFont.truetype(path, size, index=0)
                except Exception:
                    continue
    return ImageFont.load_default()


def generate_portrait_cover(lang_code: str, out_jpg: Path) -> Path:
    """Create a 1400x2000 Swiss archival portrait cover with title, version, and artwork."""
    src_art = IMAGES_DIR / COVER_IMAGE
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1400, 2000
    canvas = Image.new("RGB", (w, h), "#F4F1EA")
    draw = ImageDraw.Draw(canvas)

    # Top archival crimson bar
    draw.rectangle((0, 0, w, 24), fill="#A61C3C")

    is_zh = lang_code == "zh"
    if is_zh:
        font_kicker = _load_font((EN_SANS_FONT,) + CJK_FONT_CANDIDATES, 28, index=1)
        font_title = _load_font(CJK_FONT_CANDIDATES, 88, index=0)
        font_sub = _load_font(CJK_FONT_CANDIDATES, 38, index=0)
        font_meta = _load_font(CJK_FONT_CANDIDATES, 30, index=0)
        kicker = "UNOFFICIAL ILLUSTRATED CHRONICLE  //  EPUB 3"
        title_lines = ["赛博朋克2077", "编年史"]
        subtitle = "全彩概念插画版 · 1980s–2077 跨媒介正史与人物列传"
        footer = f"简体中文版 · {EDITION_VERSION} · 正史基准 2026.12"
    else:
        font_kicker = _load_font((EN_SANS_FONT,), 28, index=1)
        font_title = _load_font(("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", EN_SANS_FONT), 86, index=0)
        font_sub = _load_font(("/System/Library/Fonts/Supplemental/Georgia.ttf", EN_SANS_FONT), 38, index=0)
        font_meta = _load_font((EN_SANS_FONT,), 30, index=0)
        kicker = "UNOFFICIAL ILLUSTRATED ARCHIVE  //  EPUB 3"
        title_lines = ["Chronicles of", "Cyberpunk 2077"]
        subtitle = "Illustrated Edition · Nine Volumes and Appendix A"
        footer = f"English Edition · {EDITION_VERSION} · Canon through Dec 2026"

    mx = 92
    draw.text((mx, 86), kicker, fill="#A61C3C", font=font_kicker)
    y = 148
    for tline in title_lines:
        draw.text((mx, y), tline, fill="#1C1917", font=font_title)
        y += 110
    draw.rectangle((mx, y + 12, mx + 220, y + 20), fill="#E0B624")
    draw.text((mx, y + 46), subtitle, fill="#44403C", font=font_sub)

    # Full-width cropped cover artwork in the lower visual band
    art_top = 560
    art_h = 1280
    with Image.open(src_art) as im:
        rgb = im.convert("RGB")
        target_ratio = w / art_h
        src_ratio = rgb.width / rgb.height
        if src_ratio > target_ratio:
            crop_w = int(rgb.height * target_ratio)
            left = (rgb.width - crop_w) // 2
            rgb = rgb.crop((left, 0, left + crop_w, rgb.height))
        else:
            crop_h = int(rgb.width / target_ratio)
            top = (rgb.height - crop_h) // 2
            rgb = rgb.crop((0, top, rgb.width, top + crop_h))
        rgb = rgb.resize((w, art_h), Image.Resampling.LANCZOS)
        canvas.paste(rgb, (0, art_top))

    # Bottom dark archival band with edition metadata
    draw.rectangle((0, art_top + art_h, w, h), fill="#161413")
    draw.rectangle((0, art_top + art_h, w, art_top + art_h + 6), fill="#A61C3C")
    draw.text((mx, art_top + art_h + 60), footer, fill="#F4F1EA", font=font_meta)

    canvas.save(out_jpg, format="JPEG", quality=86, optimize=True, progressive=True)
    return out_jpg


def optimize_images(cache_dir: Path, max_w: int = 1400, quality: int = 82) -> dict[str, Path]:
    """Convert the 60 PNG illustrations to mobile/e-reader optimized JPEG files."""
    img_dir = cache_dir / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    mapping: dict[str, Path] = {}
    for src in sorted(IMAGES_DIR.glob("*.png")):
        dst = img_dir / (src.stem + ".jpg")
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime or dst.stat().st_size == 0:
            with Image.open(src) as im:
                rgb = im.convert("RGB")
                if rgb.width > max_w:
                    new_h = round(rgb.height * (max_w / rgb.width))
                    rgb = rgb.resize((max_w, new_h), Image.Resampling.LANCZOS)
                rgb.save(dst, format="JPEG", quality=quality, optimize=True, progressive=True)
        mapping[src.name] = dst
    return mapping


def _extract_en_graph_summary(block: str) -> list[str]:
    g = EnGraph(block)
    lines: list[str] = []
    edge_nodes = {nid for pair in g.edges for nid in pair}

    for grp in g.groups:
        members = [
            g.nodes.get(k, k)
            for k, parent in g.members.items()
            if parent == grp and k not in edge_nodes
        ]
        if members:
            grp_title = g.nodes.get(grp, grp)
            lines.append(f"{grp_title}: {'; '.join(members)}")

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
                p_short = re.sub(r"\s*[（(][^）)]*[）)]\s*$", "", p_lbl).strip()
                if p_short:
                    return f"{base} ({p_short} route)"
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


def load_en_diagrams(cache_dir: Path) -> list[list[dict[str, Any]]]:
    """Render all 18 English vector diagrams as scalable SVGs + text summaries."""
    chapters = sorted(EN_CHAPTERS_DIR.glob("*.md"))
    svg_groups = render_en_diagrams(chapters, cache_dir / "en-diagrams")
    raw_blocks = [
        block
        for ch in chapters
        for block in re.findall(r"^```mermaid\n(.*?)^```", ch.read_text(encoding="utf-8"), re.S | re.M)
    ]
    result: list[list[dict[str, Any]]] = []
    for idx, paths in enumerate(svg_groups):
        title = EN_DIAGRAM_TITLES[idx] if idx < len(EN_DIAGRAM_TITLES) else f"Diagram {idx + 1}"
        summary_lines = _extract_en_graph_summary(raw_blocks[idx]) if idx < len(raw_blocks) else []
        group: list[dict[str, Any]] = []
        for panel_i, svg_path in enumerate(paths, 1):
            panel_title = title
            fig_id = f"DIAG. {idx + 1:02d}"
            if idx == 15 and len(paths) == 2:
                panel_title = (
                    "Arasaka, the Corporate War, and Its Legacy (1/2)",
                    "V, Dogtown, and the Next Generation (2/2)",
                )[panel_i - 1]
                fig_id = f"DIAG. 16{'ab'[panel_i - 1]}"
            group.append(
                {
                    "index": idx + 1,
                    "fig_id": fig_id,
                    "path": svg_path,
                    "href": f"diagrams/{svg_path.name}",
                    "media_type": "image/svg+xml",
                    "title": panel_title,
                    "summary": summary_lines if panel_i == len(paths) else [],
                }
            )
        result.append(group)
    return result


def xhtml_doc(title: str, body_html: str, lang: str, body_class: str = "") -> str:
    cls_attr = f' class="{body_class}"' if body_class else ""
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
        f'xml:lang="{lang}" lang="{lang}">\n'
        "<head>\n"
        '  <meta charset="utf-8"/>\n'
        f"  <title>{html.escape(title)}</title>\n"
        '  <link rel="stylesheet" type="text/css" href="styles/book.css"/>\n'
        "</head>\n"
        f"<body{cls_attr}>\n"
        f"{body_html}\n"
        "</body>\n"
        "</html>\n"
    )


_BOLD_SPAN_RE = re.compile(r"\*\*([^\n]+?)\*\*(?!\*)")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def _curate_zh_bold(work: str, max_bold: int) -> str:
    """Keep up to `max_bold` highest-signal bold spans in dense Chinese prose paragraphs."""
    matches = list(_BOLD_SPAN_RE.finditer(work))
    if len(matches) <= max_bold:
        return work
    scored: list[tuple[int, int]] = []
    for idx, m in enumerate(matches):
        inner = m.group(1).strip()
        if "\x00H" in inner or len(inner) > 26:
            score = -10
        elif re.fullmatch(r"[\d\s\-–—年月日号天岁万亿%,.]+", inner):
            score = -5
        else:
            score = 2 if _CJK_RE.search(inner) else 0
            if "（" in inner or "(" in inner or "《" in inner or "“" in inner:
                score += 2
            if idx == 0:
                score += 1
        scored.append((score, idx))
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    keep = {idx for score, idx in scored[:max_bold] if score > 0}
    rebuilt: list[str] = []
    cursor = 0
    for idx, m in enumerate(matches):
        rebuilt.append(work[cursor : m.start()])
        if idx in keep:
            rebuilt.append(m.group(0))
        else:
            rebuilt.append(m.group(1))
        cursor = m.end()
    rebuilt.append(work[cursor:])
    return "".join(rebuilt)


def format_inline_xhtml(
    text: str,
    lang: str,
    file_to_xhtml: dict[str, str],
    footnotes: list[tuple[int, str]] | None = None,
    curate_bold_max: int | None = None,
) -> str:
    """Convert inline Markdown (links, badges, pop-up footnotes, code, bold, italic) to XHTML."""
    sentinels: dict[str, str] = {}

    def stash(fragment: str) -> str:
        key = f"\x00H{len(sentinels)}\x00"
        sentinels[key] = fragment
        return key

    work = text

    if footnotes is not None:
        if lang == "zh-CN":
            def zh_fn_repl(m: re.Match[str]) -> str:
                inner = m.group(1).strip()
                if inner.startswith(("详参附录", "详见卷", "详载卷", "详参卷")) and len(inner) < 20:
                    return m.group(0)
                num = len(footnotes) + 1
                note_html = format_inline_xhtml(inner, lang, file_to_xhtml, footnotes=None)
                footnotes.append((num, note_html))
                return stash(
                    f'<a epub:type="noteref" class="noteref" id="fnref-{num}" href="#fn-{num}">{num}</a>'
                )

            work = SIDENOTE_TRIGGER_RE.sub(zh_fn_repl, work)
            work = ENGLISH_SOURCE_PAREN_RE.sub(zh_fn_repl, work)
        else:
            def en_fn_repl(m: re.Match[str]) -> str:
                inner = m.group(1).strip()
                num = len(footnotes) + 1
                note_html = format_inline_xhtml(inner, lang, file_to_xhtml, footnotes=None)
                footnotes.append((num, note_html))
                return stash(
                    f'<a epub:type="noteref" class="noteref" id="fnref-{num}" href="#fn-{num}">{num}</a>'
                )

            work = EN_FOOTNOTE_RE.sub(en_fn_repl, work)

    badges = ZH_BADGES if lang == "zh-CN" else EN_BADGES
    for raw_badge, cls, label in badges:
        if raw_badge in work:
            work = work.replace(
                raw_badge,
                stash(f'<span class="badge badge-{cls}">{html.escape(label)}</span>'),
            )

    def link_repl(m: re.Match[str]) -> str:
        label_raw = m.group(1)
        url = m.group(2).strip()
        label_html = format_inline_xhtml(label_raw, lang, file_to_xhtml, footnotes=None)
        rel_m = re.match(r"^\./([^)#/]+\.md)(?:#(.+))?$", url)
        if rel_m and rel_m.group(1) in file_to_xhtml:
            target = file_to_xhtml[rel_m.group(1)]
            frag = rel_m.group(2)
            href = f"{target}#{frag}" if frag else target
            return stash(f'<a href="{html.escape(href, quote=True)}">{label_html}</a>')
        if url.startswith(("http://", "https://")):
            return stash(f'<a href="{html.escape(url, quote=True)}">{label_html}</a>')
        return stash(label_html)

    work = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_repl, work)

    def code_repl(m: re.Match[str]) -> str:
        val = m.group(1)
        if val.startswith(("http://", "https://")):
            esc = html.escape(val, quote=True)
            return stash(f'<a href="{esc}"><code>{html.escape(val)}</code></a>')
        return stash(f"<code>{html.escape(val)}</code>")

    work = re.sub(r"`([^`]+)`", code_repl, work)

    if curate_bold_max is not None and lang == "zh-CN":
        work = _curate_zh_bold(work, curate_bold_max)

    # Single left-to-right pass for ***bold-italic*** and **bold** (supports nested *italic* ending in ***)
    def strong_repl(m: re.Match[str]) -> str:
        if m.group(1) is not None:
            inner = format_inline_xhtml(m.group(1), lang, file_to_xhtml, footnotes=None)
            return stash(f"<strong><em>{inner}</em></strong>")
        inner = format_inline_xhtml(m.group(2), lang, file_to_xhtml, footnotes=None)
        return stash(f"<strong>{inner}</strong>")

    work = re.sub(
        r"(?<!\*)\*\*\*([^*\n]+?)\*\*\*(?!\*)|(?<!\*)\*\*([^\n]+?)\*\*(?!\*)",
        strong_repl,
        work,
    )

    # Italic *...*
    def i_repl(m: re.Match[str]) -> str:
        inner = format_inline_xhtml(m.group(1), lang, file_to_xhtml, footnotes=None)
        return stash(f"<em>{inner}</em>")

    work = re.sub(r"(?<!\*)\*([^\s*\n](?:[^*\n]*?[^\s*\n])?)\*(?!\*)", i_repl, work)

    parts = re.split(r"(\x00H\d+\x00)", work)
    out = [p if p in sentinels else html.escape(p) for p in parts]
    result = "".join(out)
    for _ in range(12):
        if "\x00H" not in result:
            break
        result = re.sub(r"\x00H\d+\x00", lambda m: sentinels.get(m.group(0), m.group(0)), result)
    return result


def is_slang_table(headers: list[str]) -> bool:
    joined = " ".join(strip_md_plain(h).lower() for h in headers)
    if len(headers) < 3:
        return False
    return (
        ("俚语" in joined)
        or ("slang" in joined)
        or ("英文原词" in joined and "释义" in joined)
        or ("term" in joined and "meaning" in joined and "usage" in joined)
    )


def should_render_as_cards(headers: list[str], rows: list[list[str]]) -> bool:
    """Use vertical record cards for tables that would crowd a phone or e-ink screen."""
    ncols = len(headers)
    if ncols >= 4:
        return True
    if ncols == 3:
        avg_row_chars = (
            sum(sum(len(strip_md_plain(c)) for c in r) for r in rows) / max(len(rows), 1)
        )
        has_long_latin = any(
            re.search(r"[A-Za-z]{10,}", strip_md_plain(c))
            for r in rows
            for c in r
        )
        return avg_row_chars > 54 or has_long_latin
    return False


def _is_numeric_or_date_col(header: str, rows: list[list[str]], ci: int) -> bool:
    h = strip_md_plain(header).lower()
    if any(kw in h for kw in ("年份", "日期", "数量", "槽位", "序号", "编号", "year", "date", "slots", "count", "no.")):
        return True
    vals = [strip_md_plain(r[ci]) for r in rows if ci < len(r) and strip_md_plain(r[ci])]
    if not vals:
        return True
    num_like = sum(1 for v in vals if re.fullmatch(r"[\d\s–—\-+~./%]+", v))
    return (num_like / len(vals)) > 0.5


def choose_card_primary_col(headers: list[str], rows: list[list[str]]) -> int:
    """Pick the most informative entity column as the card heading instead of index/group tags."""
    ncols = len(headers)
    if ncols < 2 or not rows:
        return 0
    col0_vals = [strip_md_plain(r[0]) for r in rows]
    h0 = strip_md_plain(headers[0]).lower()
    is_index_col = (
        h0 in ("序号", "编号", "no.", "no", "#")
        or (bool(col0_vals) and all(re.fullmatch(r"\d+", v) for v in col0_vals if v))
    )
    unique_ratio = len(set(col0_vals)) / max(len(col0_vals), 1)
    # Only demote col 0 when it is a pure index or actually repeats group tags across rows
    if not is_index_col and unique_ratio > 0.65:
        return 0
    for ci in range(1, ncols):
        if not _is_numeric_or_date_col(headers[ci], rows, ci):
            return ci
    return 0


def clean_header_label(raw_header: str, lang: str, file_to_xhtml: dict[str, str]) -> str:
    """Strip external links from column headers when repeated across card field labels."""
    plain = strip_md_plain(raw_header)
    return html.escape(plain)


def render_table_mobile(
    headers: list[str],
    rows: list[list[str]],
    lang: str,
    file_to_xhtml: dict[str, str],
    in_lexicon: bool,
    caption: str | None,
) -> tuple[str, str]:
    """Render a Markdown table as semantic <dl> lexicon/slang, smart record cards, or compact table."""
    ncols = len(headers)
    norm_rows = [(r + [""] * max(0, ncols - len(r)))[:ncols] for r in rows]
    cap_block = (
        f'<p class="table-caption">{format_inline_xhtml(caption, lang, file_to_xhtml)}</p>\n'
        if caption
        else ""
    )

    # 1. Appendix A.5 Bilingual Glossary -> Semantic <dl> with explicit lang attributes
    if in_lexicon and ncols >= 4:
        alt_lang = "en" if lang == "zh-CN" else "zh-CN"
        items = []
        for r in norm_rows:
            num_txt = strip_md_plain(r[0]).zfill(2)
            primary_html = format_inline_xhtml(r[1], lang, file_to_xhtml)
            alt_html = format_inline_xhtml(r[2], lang, file_to_xhtml)
            def_html = format_inline_xhtml(r[3], lang, file_to_xhtml)
            items.append(
                f'  <dt><span class="lex-num">{html.escape(num_txt)}</span>'
                f'<span class="lex-primary">{primary_html}</span>'
                f'<span class="lex-alt" lang="{alt_lang}" xml:lang="{alt_lang}">{alt_html}</span></dt>\n'
                f"  <dd>{def_html}</dd>"
            )
        return (
            f'{cap_block}<dl class="lex-list">\n{chr(10).join(items)}\n</dl>',
            "lexicon",
        )

    # 2. Vol 8 Street Slang Table -> Semantic <dl> dictionary entries (eliminates 320px overflow)
    if is_slang_table(headers) and ncols >= 3:
        items = []
        for r in norm_rows:
            term_html = format_inline_xhtml(r[0], lang, file_to_xhtml)
            meaning_html = format_inline_xhtml(r[1], lang, file_to_xhtml)
            usage_html = format_inline_xhtml(r[2], lang, file_to_xhtml)
            alt_attr = ' lang="en" xml:lang="en"' if lang == "zh-CN" else ""
            items.append(
                f'  <dt><span class="lex-primary"{alt_attr}>{term_html}</span>'
                f'<span class="lex-alt">{meaning_html}</span></dt>\n'
                f"  <dd>{usage_html}</dd>"
            )
        return (
            f'{cap_block}<dl class="lex-list">\n{chr(10).join(items)}\n</dl>',
            "lexicon",
        )

    # 3. Wide Tables -> Smart-titled Stacked Archival Record Cards
    if should_render_as_cards(headers, norm_rows):
        primary_col = choose_card_primary_col(headers, norm_rows)
        # Preserve any external links from table headers once above the card list
        header_links: list[tuple[str, str]] = []
        seen_urls: set[str] = set()
        for raw_h in headers:
            for lbl, url in re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", raw_h):
                if url not in seen_urls:
                    seen_urls.add(url)
                    header_links.append((strip_md_plain(lbl), url))
        sources_block = ""
        if header_links:
            src_prefix = "参考来源：" if lang == "zh-CN" else "Sources: "
            link_html = " · ".join(
                f'<a href="{html.escape(url, quote=True)}">{html.escape(lbl)}</a>'
                for lbl, url in header_links
            )
            sources_block = f'<p class="table-sources">{src_prefix}{link_html}</p>\n'

        cards = []
        for r in norm_rows:
            head_val = format_inline_xhtml(r[primary_col], lang, file_to_xhtml)
            if primary_col != 0:
                group_txt = strip_md_plain(r[0])
                badge_html = f'<span class="record-head-label">{html.escape(group_txt)}</span>'
            else:
                h0_plain = strip_md_plain(headers[0])
                badge_html = f'<span class="record-head-label">{html.escape(h0_plain)}</span>'

            fields = []
            total_chars = len(strip_md_plain(r[primary_col]))
            for ci in range(ncols):
                if ci == primary_col or (primary_col != 0 and ci == 0):
                    continue
                cell_val = r[ci].strip()
                if not cell_val or cell_val == "—":
                    continue
                total_chars += len(strip_md_plain(cell_val))
                lbl_html = clean_header_label(headers[ci], lang, file_to_xhtml)
                val_html = format_inline_xhtml(cell_val, lang, file_to_xhtml)
                fields.append(
                    f'    <div class="record-field"><span class="field-label">{lbl_html}</span>'
                    f'<span class="field-val">{val_html}</span></div>'
                )
            card_cls = "record-card long" if (total_chars > 140 or len(fields) >= 3) else "record-card"
            cards.append(
                f'  <div class="{card_cls}">\n'
                f'    <div class="record-head">{badge_html}{head_val}</div>\n'
                f"{chr(10).join(fields)}\n"
                "  </div>"
            )
        return (
            f'{cap_block}{sources_block}<div class="record-list">\n{chr(10).join(cards)}\n</div>',
            "cards",
        )

    # 4. Compact 2-col or short 3-col Tables -> Clean 3-line Booktabs Table
    th_cells = "".join(f"<th>{format_inline_xhtml(h, lang, file_to_xhtml)}</th>" for h in headers)
    tr_rows = []
    for r in norm_rows:
        tds = "".join(f"<td>{format_inline_xhtml(c, lang, file_to_xhtml)}</td>" for c in r)
        tr_rows.append(f"<tr>{tds}</tr>")
    return (
        '<div class="table-wrap">\n'
        f"{cap_block}"
        "<table>\n"
        f"<thead><tr>{th_cells}</tr></thead>\n"
        f"<tbody>\n{chr(10).join(tr_rows)}\n</tbody>\n"
        "</table>\n"
        "</div>",
        "table",
    )


def render_blockquote_xhtml(
    bq_lines: list[str], lang: str, file_to_xhtml: dict[str, str]
) -> str:
    """Render blockquote content, preserving embedded bullet and numbered lists."""
    parts: list[str] = []
    ul_items: list[str] = []
    ol_items: list[tuple[int, str]] = []

    def flush_lists() -> None:
        if ul_items:
            parts.append("<ul>\n" + "\n".join(ul_items) + "\n</ul>")
            ul_items.clear()
        if ol_items:
            first_n = ol_items[0][0]
            start_attr = f' start="{first_n}"' if first_n != 1 else ""
            lis = "\n".join(f"  <li>{txt}</li>" for _n, txt in ol_items)
            parts.append(f"<ol{start_attr}>\n{lis}\n</ol>")
            ol_items.clear()

    for bl in bq_lines:
        if not bl:
            flush_lists()
            continue
        m_ul = re.match(r"^[-*]\s+(.+)$", bl)
        m_ol = re.match(r"^(\d+)\.\s+(.+)$", bl)
        if m_ul:
            if ol_items:
                flush_lists()
            ul_items.append(f"  <li>{format_inline_xhtml(m_ul.group(1), lang, file_to_xhtml)}</li>")
        elif m_ol:
            if ul_items:
                flush_lists()
            ol_items.append((int(m_ol.group(1)), format_inline_xhtml(m_ol.group(2), lang, file_to_xhtml)))
        else:
            flush_lists()
            parts.append(f"<p>{format_inline_xhtml(bl, lang, file_to_xhtml)}</p>")
    flush_lists()
    return '<blockquote class="dossier">\n' + "\n".join(parts) + "\n</blockquote>"


def parse_chapter_md(
    md_text: str,
    lang: str,
    filename: str,
    file_to_xhtml: dict[str, str],
    image_map: dict[str, Path],
    diagrams_for_chapter: list[list[dict[str, Any]]],
) -> dict[str, Any]:
    """Parse a chapter Markdown file into title metadata, section TOC, and mobile-optimized XHTML."""
    lines = md_text.splitlines()
    title = ""
    subtitle = ""
    epigraph = ""
    coord_note = ""
    i = 0

    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("# "):
            raw_h1 = s[2:].strip()
            if lang == "zh-CN":
                raw_h1 = re.sub(r"^(?:卷[一二三四五六七八九]|附录)[：:]\s*", "", raw_h1)
                if "——" in raw_h1:
                    title, subtitle = [p.strip() for p in raw_h1.split("——", 1)]
                else:
                    title = raw_h1
            else:
                if ": " in raw_h1:
                    title = raw_h1.split(": ", 1)[1].strip()
                else:
                    title = raw_h1
            i += 1
            break
        i += 1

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
            if lang == "zh-CN":
                if "编年坐标" in joined or "编纂基准" in joined:
                    coord_note = re.sub(r"^\*\*(?:编年坐标|编纂基准)\*\*[：:]\s*", "", joined)
                elif not epigraph:
                    epigraph = joined
            else:
                if joined.startswith("**Chronology.**"):
                    coord_note = joined.split("** ", 1)[1] if "** " in joined else joined
                elif not epigraph:
                    epigraph = joined
            continue
        break

    body_lines = lines[i:]
    out: list[str] = []
    sections: list[tuple[str, str]] = []
    footnotes: list[tuple[int, str]] = []
    used_ids: set[str] = set()
    used_images: list[str] = []
    used_diagrams: list[dict[str, Any]] = []
    diag_cursor = 0
    pending_table_caption: str | None = None
    table_count = 0
    card_table_count = 0
    lexicon_table_count = 0
    mermaid_count = 0
    is_appendix = filename.startswith("10-")
    is_vol9 = filename.startswith("09-")
    in_lexicon = False

    def unique_id(raw_heading: str) -> str:
        base = slugify_heading(raw_heading)
        cand = base
        num = 2
        while cand in used_ids:
            cand = f"{base}-{num}"
            num += 1
        used_ids.add(cand)
        return cand

    k = 0
    n = len(body_lines)
    while k < n:
        line = body_lines[k]
        stripped = line.strip()
        if stripped == "" or stripped == "---":
            k += 1
            continue

        # Mermaid diagram block (strict: never silently fall back to raw code)
        if stripped.startswith("```mermaid"):
            mermaid_count += 1
            k += 1
            while k < n and body_lines[k].strip() != "```":
                k += 1
            k += 1
            if diag_cursor >= len(diagrams_for_chapter):
                raise RuntimeError(
                    f"Missing rendered diagram #{diag_cursor + 1} for {filename}; aborting release build."
                )
            panels = diagrams_for_chapter[diag_cursor]
            diag_cursor += 1
            for panel in panels:
                used_diagrams.append(panel)
                fig_id = str(panel["fig_id"])
                cap_txt = html.escape(str(panel["title"]))
                summary_lines = panel.get("summary") or []
                details_block = ""
                if summary_lines:
                    sum_lbl = "查看图解文字版（可搜索）" if lang == "zh-CN" else "Text summary of diagram"
                    sum_lis = "\n".join(f"    <li>{html.escape(str(s))}</li>" for s in summary_lines)
                    details_block = (
                        '\n<details class="diag-text">\n'
                        f"  <summary>{sum_lbl}</summary>\n"
                        f"  <ul>\n{sum_lis}\n  </ul>\n"
                        "</details>"
                    )
                out.append(
                    '<figure class="diagram">\n'
                    f'  <img src="{html.escape(str(panel["href"]), quote=True)}" alt="{cap_txt}"/>\n'
                    f'  <figcaption><span class="fig-id">{html.escape(fig_id)}</span>{cap_txt}</figcaption>\n'
                    "</figure>"
                    f"{details_block}"
                )
            continue

        # Other fenced code blocks
        if stripped.startswith("```"):
            k += 1
            c_lines = []
            while k < n and body_lines[k].strip() != "```":
                c_lines.append(body_lines[k])
                k += 1
            k += 1
            out.append(f'<pre class="code-block">{html.escape(chr(10).join(c_lines))}</pre>')
            continue

        # Image + italic caption
        img_m = re.match(r"^!\[([^\]]*)\]\(\.\./assets/images/([^)]+)\)\s*$", stripped)
        if img_m:
            alt = img_m.group(1)
            fname = img_m.group(2)
            cap_raw = alt
            if k + 1 < n and re.match(r"^\*.*\*$", body_lines[k + 1].strip()):
                cap_raw = body_lines[k + 1].strip().strip("*")
                k += 1
            k += 1
            if fname not in image_map:
                raise FileNotFoundError(f"Missing image referenced in {filename}: {fname}")
            used_images.append(fname)
            jpg_href = f"images/{Path(fname).stem}.jpg"
            fig_id = ""
            cap_body = cap_raw
            m_zh = re.match(r"^图\s*([A-Za-z0-9\.]+)[：:]\s*(.+)$", cap_raw)
            m_en = re.match(r"^Figure\s+([A-Za-z0-9\.]+)[：:]\s*(.+)$", cap_raw)
            if m_zh:
                fig_id = f"图 {m_zh.group(1)}"
                cap_body = m_zh.group(2)
            elif m_en:
                fig_id = f"Figure {m_en.group(1)}"
                cap_body = m_en.group(2)
            cap_html = format_inline_xhtml(cap_body, lang, file_to_xhtml)
            prefix = f'<span class="fig-id">{html.escape(fig_id)}</span>' if fig_id else ""
            out.append(
                '<figure class="plate">\n'
                f'  <img src="{html.escape(jpg_href, quote=True)}" alt="{html.escape(alt, quote=True)}"/>\n'
                f"  <figcaption>{prefix}{cap_html}</figcaption>\n"
                "</figure>"
            )
            continue

        # H2 Heading
        if stripped.startswith("## "):
            h2_raw = stripped[3:].strip()
            h2_plain = strip_md_plain(h2_raw)
            if is_appendix:
                in_lexicon = h2_plain.startswith("A.5")
            hid = unique_id(h2_raw)
            sections.append((hid, h2_plain))
            out.append(f'<h2 id="{hid}">{format_inline_xhtml(h2_raw, lang, file_to_xhtml)}</h2>')
            k += 1
            continue

        # H3 Heading
        if stripped.startswith("### "):
            h3_raw = stripped[4:].strip()
            if lang == "zh-CN" and re.match(r"^表\s*[A-Za-z0-9\-]+", h3_raw):
                pending_table_caption = h3_raw
            else:
                hid = unique_id(h3_raw)
                out.append(f'<h3 id="{hid}">{format_inline_xhtml(h3_raw, lang, file_to_xhtml)}</h3>')
            k += 1
            continue

        # H4 Heading
        if stripped.startswith("#### "):
            h4_raw = stripped[5:].strip()
            if lang == "zh-CN" and re.match(r"^表\s*[A-Za-z0-9\-]+", h4_raw):
                pending_table_caption = h4_raw
            else:
                hid = unique_id(h4_raw)
                out.append(f'<h4 id="{hid}">{format_inline_xhtml(h4_raw, lang, file_to_xhtml)}</h4>')
            k += 1
            continue

        # Markdown Table
        if "|" in stripped and k + 1 < n and re.match(
            r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", body_lines[k + 1]
        ):
            table_count += 1
            headers = split_md_table_row(line)
            k += 2
            rows: list[list[str]] = []
            while k < n and "|" in body_lines[k].strip() and body_lines[k].strip() != "":
                rows.append(split_md_table_row(body_lines[k]))
                k += 1
            rendered_html, mode = render_table_mobile(
                headers, rows, lang, file_to_xhtml, in_lexicon, pending_table_caption
            )
            if mode == "cards":
                card_table_count += 1
            elif mode == "lexicon":
                lexicon_table_count += 1
            pending_table_caption = None
            out.append(rendered_html)
            continue

        # Blockquote -> Archival Dossier (preserving embedded lists!)
        if stripped.startswith(">"):
            bq_lines = []
            while k < n and body_lines[k].strip().startswith(">"):
                bq_lines.append(body_lines[k].strip()[1:].strip())
                k += 1
            out.append(render_blockquote_xhtml(bq_lines, lang, file_to_xhtml))
            continue

        # Unordered list (supports nested sub-lists and loose blank lines)
        if re.match(r"^[-*]\s+", stripped):
            items_html: list[str] = []
            while k < n:
                raw_ln = body_lines[k]
                ls = raw_ln.strip()
                m_ul = re.match(r"^[-*]\s+(.+)$", ls)
                if not m_ul or raw_ln.startswith("  "):
                    break
                item_parts = [format_inline_xhtml(m_ul.group(1), lang, file_to_xhtml, footnotes=footnotes)]
                k += 1
                sub_ol: list[tuple[int, str]] = []
                sub_ul: list[str] = []
                while k < n:
                    nxt = body_lines[k]
                    ns = nxt.strip()
                    if ns == "":
                        # Peek ahead: continue only if next non-empty line is indented sub-item
                        p = k + 1
                        while p < n and body_lines[p].strip() == "":
                            p += 1
                        if p < n and body_lines[p].startswith("  "):
                            k += 1
                            continue
                        break
                    if nxt.startswith("  "):
                        m_sub_ol = re.match(r"^\s+(\d+)\.\s+(.+)$", nxt)
                        m_sub_ul = re.match(r"^\s+[-*]\s+(.+)$", nxt)
                        if m_sub_ol:
                            sub_ol.append((int(m_sub_ol.group(1)), format_inline_xhtml(m_sub_ol.group(2), lang, file_to_xhtml, footnotes=footnotes)))
                        elif m_sub_ul:
                            sub_ul.append(format_inline_xhtml(m_sub_ul.group(1), lang, file_to_xhtml, footnotes=footnotes))
                        else:
                            item_parts.append(f"<p>{format_inline_xhtml(ns, lang, file_to_xhtml, footnotes=footnotes)}</p>")
                        k += 1
                        continue
                    break
                if sub_ol:
                    s_start = f' start="{sub_ol[0][0]}"' if sub_ol[0][0] != 1 else ""
                    sub_lis = "\n".join(f"    <li>{txt}</li>" for _num, txt in sub_ol)
                    item_parts.append(f"\n  <ol{s_start}>\n{sub_lis}\n  </ol>")
                if sub_ul:
                    sub_lis = "\n".join(f"    <li>{txt}</li>" for txt in sub_ul)
                    item_parts.append(f"\n  <ul>\n{sub_lis}\n  </ul>")
                items_html.append(f"<li>{''.join(item_parts)}</li>")
            out.append("<ul>\n" + "\n".join(items_html) + "\n</ul>")
            continue

        # Ordered list (preserves explicit start="N", loose blank lines, and nested sub-bullets!)
        if re.match(r"^\d+\.\s+", stripped):
            ol_items: list[tuple[int, str]] = []
            while k < n:
                raw_ln = body_lines[k]
                ls = raw_ln.strip()
                m_ol = re.match(r"^(\d+)\.\s+(.+)$", ls)
                if not m_ol or raw_ln.startswith("  "):
                    break
                item_num = int(m_ol.group(1))
                item_parts = [format_inline_xhtml(m_ol.group(2), lang, file_to_xhtml, footnotes=footnotes)]
                k += 1
                sub_ul: list[str] = []
                while k < n:
                    nxt = body_lines[k]
                    ns = nxt.strip()
                    if ns == "":
                        p = k + 1
                        while p < n and body_lines[p].strip() == "":
                            p += 1
                        if p < n and (body_lines[p].startswith("  ") or re.match(r"^\d+\.\s+", body_lines[p].strip())):
                            # If next non-empty line is indented, stay inside this <li>; if it's next top-level ol item, break inner loop
                            if body_lines[p].startswith("  "):
                                k += 1
                                continue
                            k = p
                        break
                    if nxt.startswith("  "):
                        m_sub_ul = re.match(r"^\s+[-*]\s+(.+)$", nxt)
                        if m_sub_ul:
                            sub_ul.append(format_inline_xhtml(m_sub_ul.group(1), lang, file_to_xhtml, footnotes=footnotes))
                        else:
                            if sub_ul:
                                sub_lis = "\n".join(f"    <li>{txt}</li>" for txt in sub_ul)
                                item_parts.append(f"\n  <ul>\n{sub_lis}\n  </ul>")
                                sub_ul.clear()
                            item_parts.append(f"\n  <p>{format_inline_xhtml(ns, lang, file_to_xhtml, footnotes=footnotes)}</p>")
                        k += 1
                        continue
                    break
                if sub_ul:
                    sub_lis = "\n".join(f"    <li>{txt}</li>" for txt in sub_ul)
                    item_parts.append(f"\n  <ul>\n{sub_lis}\n  </ul>")
                ol_items.append((item_num, "".join(item_parts)))

            first_num = ol_items[0][0]
            start_attr = f' start="{first_num}"' if first_num != 1 else ""
            rendered_lis: list[str] = []
            expected = first_num
            for num, content in ol_items:
                val_attr = f' value="{num}"' if num != expected else ""
                rendered_lis.append(f"<li{val_attr}>{content}</li>")
                expected = num + 1
            out.append(f"<ol{start_attr}>\n" + "\n".join(rendered_lis) + "\n</ol>")
            continue

        # Regular paragraph (eligible for pop-up footnotes + Chinese bold curation)
        para_lines = [stripped]
        k += 1
        while k < n:
            ns = body_lines[k].strip()
            if (
                ns == ""
                or ns == "---"
                or ns.startswith(("#", ">", "```", "![", "|"))
                or re.match(r"^(?:[-*]|\d+\.)\s+", ns)
            ):
                break
            para_lines.append(ns)
            k += 1
        para_raw = " ".join(para_lines)
        curate_cap = None if (lang != "zh-CN" or is_vol9) else 2
        out.append(
            f"<p>{format_inline_xhtml(para_raw, lang, file_to_xhtml, footnotes=footnotes, curate_bold_max=curate_cap)}</p>"
        )

    if footnotes:
        fn_heading = "注释与出处" if lang == "zh-CN" else "Notes &amp; Sources"
        fn_items = [
            f'  <aside epub:type="footnote" class="footnote-item" id="fn-{num}">'
            f'<span class="fn-num">{num}.</span>{note_html}'
            f' <a class="fn-back" href="#fnref-{num}">↩</a></aside>'
            for num, note_html in footnotes
        ]
        out.append(
            '<section epub:type="footnotes" class="footnotes">\n'
            f"  <h2>{fn_heading}</h2>\n"
            f"{chr(10).join(fn_items)}\n"
            "</section>"
        )

    return {
        "title": title,
        "subtitle": subtitle,
        "epigraph": epigraph,
        "coord_note": coord_note,
        "sections": sections,
        "body_html": "\n".join(out),
        "used_images": used_images,
        "used_diagrams": used_diagrams,
        "table_count": table_count,
        "card_table_count": card_table_count,
        "lexicon_table_count": lexicon_table_count,
        "footnote_count": len(footnotes),
        "mermaid_count": mermaid_count,
    }


def _render_nav_lis(nodes: list[dict[str, Any]], indent: int = 4) -> str:
    pad = " " * indent
    lines: list[str] = []
    for node in nodes:
        href = html.escape(node["href"], quote=True)
        label = html.escape(node["label"])
        children = node.get("children") or []
        if children:
            child_html = _render_nav_lis(children, indent + 4)
            lines.append(
                f'{pad}<li><a href="{href}">{label}</a>\n'
                f"{pad}  <ol>\n{child_html}\n{pad}  </ol>\n{pad}</li>"
            )
        else:
            lines.append(f'{pad}<li><a href="{href}">{label}</a></li>')
    return "\n".join(lines)


def _render_ncx_points(nodes: list[dict[str, Any]], counter: list[int], indent: int = 4) -> str:
    pad = " " * indent
    lines: list[str] = []
    for node in nodes:
        counter[0] += 1
        order = counter[0]
        href = html.escape(node["href"], quote=True)
        label = html.escape(node["label"])
        np_id = f"np-{order:03d}"
        children = node.get("children") or []
        if children:
            child_xml = _render_ncx_points(children, counter, indent + 2)
            lines.append(
                f'{pad}<navPoint id="{np_id}" playOrder="{order}">\n'
                f"{pad}  <navLabel><text>{label}</text></navLabel>\n"
                f'{pad}  <content src="{href}"/>\n'
                f"{child_xml}\n"
                f"{pad}</navPoint>"
            )
        else:
            lines.append(
                f'{pad}<navPoint id="{np_id}" playOrder="{order}">\n'
                f"{pad}  <navLabel><text>{label}</text></navLabel>\n"
                f'{pad}  <content src="{href}"/>\n'
                f"{pad}</navPoint>"
            )
    return "\n".join(lines)


def build_edition(lang_code: str, out_path: Path) -> dict[str, Any]:
    """Build either 'zh' or 'en' mobile-optimized EPUB 3 archive atomically."""
    is_zh = lang_code == "zh"
    lang_tag = "zh-CN" if is_zh else "en"
    body_cls = "lang-zh" if is_zh else "lang-en"
    chapters_dir = ZH_CHAPTERS_DIR if is_zh else EN_CHAPTERS_DIR
    parts_raw = ZH_PARTS_CONFIG if is_zh else EN_PARTS_CONFIG

    book_title = "赛博朋克2077编年史（全彩概念插画版）" if is_zh else "Chronicles of Cyberpunk 2077 — Illustrated Edition"
    book_subtitle = (
        "1980s–2077 跨媒介正史、断代书志与人物列传"
        if is_zh
        else "An Unofficial Illustrated History of Night City (1980s–2077)"
    )
    book_author = "Cyberpunk 2077 Chronicles Project"
    book_uuid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{REPO_URL}#epub-{lang_code}-v1"))
    modified_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    with tempfile.TemporaryDirectory(prefix=f"cp2077-epub-{lang_code}-") as tmp_str:
        cache_dir = Path(tmp_str)
        image_map = optimize_images(cache_dir)
        cover_jpg = generate_portrait_cover(lang_code, cache_dir / f"cover-{lang_code}.jpg")

        zh_chapters = sorted(ZH_CHAPTERS_DIR.glob("*.md"))
        if is_zh:
            all_diags_seq = render_zh_diagrams(zh_chapters, cache_dir / "zh-diagrams")
        else:
            all_diags_seq = load_en_diagrams(cache_dir)
        diag_seq_idx = 0

        parts: list[dict[str, Any]] = []
        file_to_xhtml: dict[str, str] = {}
        for p_idx, p in enumerate(parts_raw, 1):
            vols = []
            for entry in p["files"]:
                if is_zh:
                    fn, vnum, vlabel, crumb, _rhead, era, anchor, desc = entry
                    if fn.startswith("10-"):
                        desc = desc.replace("双栏双语辞典", "84 条双语词条")
                else:
                    fn, vnum, vlabel, crumb, era, anchor, desc = entry
                xhtml_name = f"{anchor}.xhtml"
                file_to_xhtml[fn] = xhtml_name
                vols.append(
                    {
                        "file": fn,
                        "vnum": vnum,
                        "vlabel": vlabel,
                        "crumb": crumb,
                        "era": era,
                        "anchor": anchor,
                        "xhtml": xhtml_name,
                        "desc": desc,
                    }
                )
            epi_text = p["epigraph"]
            if is_zh and p["roman"] == "A":
                epi_text = epi_text.replace("双栏术语辞典", "84 条双语词条")
            parts.append(
                {
                    "index": p_idx,
                    "roman": p["roman"],
                    "kicker": p["en_label"] if is_zh else p["kicker"],
                    "title": p["cn_title"] if is_zh else p["title"],
                    "era_range": p["era_range"],
                    "epigraph": epi_text,
                    "xhtml": f"part-{p_idx}.xhtml",
                    "vols": vols,
                }
            )

        parsed_vols: dict[str, dict[str, Any]] = {}
        all_used_images: set[str] = set()
        all_used_diagrams: dict[str, dict[str, Any]] = {}
        total_tables = 0
        total_cards = 0
        total_lexicon = 0
        total_footnotes = 0
        total_mermaids = 0

        for part in parts:
            for v in part["vols"]:
                md_path = chapters_dir / v["file"]
                md_text = md_path.read_text(encoding="utf-8")
                m_count = sum(1 for ln in md_text.splitlines() if ln.strip().startswith("```mermaid"))
                ch_diags = all_diags_seq[diag_seq_idx : diag_seq_idx + m_count]
                diag_seq_idx += m_count

                parsed = parse_chapter_md(md_text, lang_tag, v["file"], file_to_xhtml, image_map, ch_diags)
                parsed_vols[v["xhtml"]] = parsed
                all_used_images.update(parsed["used_images"])
                for d in parsed["used_diagrams"]:
                    all_used_diagrams[str(d["href"])] = d
                total_tables += parsed["table_count"]
                total_cards += parsed["card_table_count"]
                total_lexicon += parsed["lexicon_table_count"]
                total_footnotes += parsed["footnote_count"]
                total_mermaids += parsed["mermaid_count"]

        if len(all_used_diagrams) != 19:
            raise RuntimeError(f"Expected 19 rendered SVG diagram panels, got {len(all_used_diagrams)}")

        oebps_files: dict[str, bytes] = {}
        oebps_files["styles/book.css"] = BOOK_CSS.encode("utf-8")

        # 1. Portrait Cover (distinct ZH / EN title + artwork)
        cover_href = f"images/cover-{lang_code}.jpg"
        oebps_files[cover_href] = cover_jpg.read_bytes()
        with Image.open(cover_jpg) as cim:
            cw, ch = cim.size
        cover_body = (
            '<div class="cover-wrap">\n'
            f'  <svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="100%" height="100%" viewBox="0 0 {cw} {ch}" preserveAspectRatio="xMidYMid meet">\n'
            f'    <image width="{cw}" height="{ch}" xlink:href="{cover_href}"/>\n'
            "  </svg>\n"
            "</div>"
        )
        oebps_files["cover.xhtml"] = xhtml_doc(book_title, cover_body, lang_tag, "cover-page").encode("utf-8")

        # 2. Title Page (verified actual stats + version + spoiler notice)
        total_images_count = len(all_used_images) + 1  # 59 interior plates + 1 portrait cover = 60
        if is_zh:
            stats_line = (
                f"九卷正文与附录 A · {total_images_count} 幅全彩插画 · "
                f"{total_tables} 张对照表（{total_cards} 组档案卡 · {total_lexicon} 组辞书）· "
                f"18 组架构图（{len(all_used_diagrams)} 幅矢量图版）· 正史基准 2026.12"
            )
            title_body = (
                '<div class="title-page">\n'
                '  <p class="kicker">UNOFFICIAL ILLUSTRATED ARCHIVE // EPUB 3</p>\n'
                f'  <h1 class="book-title">{html.escape(book_title)}</h1>\n'
                f'  <p class="book-subtitle">{html.escape(book_subtitle)}</p>\n'
                f'  <p class="edition-line">简体中文 · {EDITION_VERSION}</p>\n'
                '  <div class="tagline">“High Tech, Low Life. Style Over Substance.”<br/>高科技，低生活；风格凌驾于实质之上。</div>\n'
                f'  <p class="meta-rule">{html.escape(stats_line)}</p>\n'
                '  <p class="spoiler-notice"><strong>剧透提示：</strong>全书涉及《赛博朋克2077》本体、《往日之影》及《边缘行者》双季关键剧情与全结局（含《高塔》2079 年尾声）。</p>\n'
                "</div>"
            )
        else:
            stats_line = (
                f"Nine volumes and Appendix A · {total_images_count} illustrations · "
                f"{total_tables} tables · 18 diagrams ({len(all_used_diagrams)} SVG panels) · Canon through Dec 2026"
            )
            title_body = (
                '<div class="title-page">\n'
                '  <p class="kicker">UNOFFICIAL ILLUSTRATED ARCHIVE // EPUB 3</p>\n'
                f'  <h1 class="book-title">{html.escape(book_title)}</h1>\n'
                f'  <p class="book-subtitle">{html.escape(book_subtitle)}</p>\n'
                f'  <p class="edition-line">English Edition · {EDITION_VERSION}</p>\n'
                '  <div class="tagline">“High tech, low life. Style over substance.”</div>\n'
                f'  <p class="meta-rule">{html.escape(stats_line)}</p>\n'
                '  <p class="spoiler-notice"><strong>Spoilers throughout:</strong> This book covers all major endings of <em>Cyberpunk 2077</em> and <em>Phantom Liberty</em>, both <em>Edgerunners</em> seasons, and the 2079 epilogue to <em>The Tower</em>.</p>\n'
                "</div>"
            )
        oebps_files["titlepage.xhtml"] = xhtml_doc(book_title, title_body, lang_tag, body_cls).encode("utf-8")

        # 3. Colophon / Disclaimer
        if is_zh:
            colophon_body = (
                '<div class="colophon">\n'
                "  <h1>版权声明与编纂说明</h1>\n"
                "  <ul>\n"
                "    <li><strong>非官方非商业同人作品</strong>：本项目与 CD PROJEKT S.A.（CD PROJEKT RED）及 R. Talsorian Games 无任何隶属、授权或背书关系；《赛博朋克2077》与桌游宇宙相关名称、角色、设定与商标权利均归各自版权方所有，遵循 CDPR 官方《同人内容指南》。</li>\n"
                "    <li><strong>免费阅读与分享 · 严禁倒卖</strong>：正文、图版与电子书成品遵循 CC BY-NC-ND 4.0 + 非官方同人声明，严禁商用、印刷售卖或设置付费墙。若您通过付费渠道获取本作品，请立即申请退款。</li>\n"
                "    <li><strong>AI 辅助插画透明声明</strong>：全书概念插画均由 AI 辅助生成并经人工按游戏设定校验，仅供非商业同人视觉呈现，并非官方原画。</li>\n"
                "    <li><strong>电子书阅读提示</strong>：本版面向手机与电纸书阅读器设计，宽表已重排为竖向档案卡片，附录术语与俚语采用辞书词条结构；部分阅读器支持点击上标弹出注释或放大图表，具体交互方式因应用而异。</li>\n"
                f"    <li><strong>版本信息</strong>：简体中文版 {EDITION_VERSION}（正史收录截至 2026 年 12 月）。</li>\n"
                "  </ul>\n"
                "</div>"
            )
        else:
            colophon_body = (
                '<div class="colophon">\n'
                "  <h1>Colophon &amp; Unofficial Fan Work Notice</h1>\n"
                "  <ul>\n"
                "    <li><strong>Unofficial, Noncommercial Fan Project</strong>: This edition has no affiliation with or endorsement, sponsorship, or approval from CD PROJEKT S.A. (CD PROJEKT RED) or R. Talsorian Games. All trademarks, characters, and settings belong to their respective owners. Published in accordance with CD PROJEKT RED’s Fan Content Guidelines.</li>\n"
                "    <li><strong>Free to Read and Share</strong>: Compilation text, illustrations, and compiled editions are licensed under CC BY-NC-ND 4.0. Do not sell copies, place behind a paywall, or use commercially. If you paid for this file, please request a refund.</li>\n"
                "    <li><strong>AI-Assisted Illustrations</strong>: All concept plates were created with AI-assisted image generation and manually reviewed against lore settings. They are unofficial fan illustrations, not official artwork.</li>\n"
                "    <li><strong>E-Reader Notes</strong>: Designed for reflowable reading on phones and e-ink devices. Wide tables are formatted as vertical archival cards, and glossary entries use semantic definition lists. Some readers support pop-up footnotes and diagram zoom depending on the app.</li>\n"
                f"    <li><strong>Edition</strong>: English Edition {EDITION_VERSION} (canon coverage through December 2026).</li>\n"
                "  </ul>\n"
                "</div>"
            )
        oebps_files["colophon.xhtml"] = xhtml_doc(
            "版权声明与编纂说明" if is_zh else "Colophon & Notice", colophon_body, lang_tag, body_cls
        ).encode("utf-8")

        # 4. Build Parts, Volumes, and a SINGLE unified TOC Tree (92 entries in strict pre-order)
        spine_ids: list[str] = ["cover", "titlepage", "colophon", "nav"]
        toc_tree: list[dict[str, Any]] = [
            {"label": "扉页" if is_zh else "Title Page", "href": "titlepage.xhtml"},
            {"label": "版权声明与编纂说明" if is_zh else "Colophon & Notice", "href": "colophon.xhtml"},
        ]

        for part in parts:
            vol_list_html = []
            part_children: list[dict[str, Any]] = []
            for v in part["vols"]:
                pv = parsed_vols[v["xhtml"]]
                display_vol = f"{v['vlabel']} · {pv['title']}"
                vol_list_html.append(
                    f'    <li><a href="{v["xhtml"]}">{html.escape(display_vol)}</a>'
                    f'<span class="vol-desc">{html.escape(v["desc"])}</span></li>'
                )

                epi_html = (
                    f'  <div class="epigraph">{format_inline_xhtml(pv["epigraph"], lang_tag, file_to_xhtml)}</div>\n'
                    if pv["epigraph"]
                    else ""
                )
                coord_html = (
                    f'  <div class="coord-strip"><strong>{"编年坐标：" if is_zh else "Chronology: "}</strong>'
                    f'{format_inline_xhtml(pv["coord_note"], lang_tag, file_to_xhtml)}</div>\n'
                    if pv["coord_note"]
                    else ""
                )
                sub_html = (
                    f'  <p class="volume-subtitle">{html.escape(pv["subtitle"])}</p>\n'
                    if pv["subtitle"]
                    else ""
                )
                vol_body = (
                    '<header class="volume-header">\n'
                    f'  <p class="kicker">{html.escape(v["crumb"])} · {html.escape(v["era"])}</p>\n'
                    f'  <h1 class="volume-title">{html.escape(display_vol)}</h1>\n'
                    f"{sub_html}"
                    f"{epi_html}"
                    f"{coord_html}"
                    "</header>\n"
                    f'{pv["body_html"]}'
                )
                oebps_files[v["xhtml"]] = xhtml_doc(display_vol, vol_body, lang_tag, body_cls).encode("utf-8")

                sec_children = [
                    {"label": stitle, "href": f"{v['xhtml']}#{sid}"}
                    for sid, stitle in pv["sections"]
                ]
                part_children.append({"label": display_vol, "href": v["xhtml"], "children": sec_children})

            part_body = (
                '<div class="part-divider">\n'
                f'  <p class="part-roman">{html.escape(part["roman"])}</p>\n'
                f'  <p class="kicker">{html.escape(part["kicker"])}</p>\n'
                f'  <h1 class="part-title">{html.escape(part["title"])}</h1>\n'
                f'  <p class="part-era">{html.escape(part["era_range"])}</p>\n'
                f'  <div class="part-epigraph">{html.escape(part["epigraph"])}</div>\n'
                '  <ul class="part-vols">\n'
                f"{chr(10).join(vol_list_html)}\n"
                "  </ul>\n"
                "</div>"
            )
            oebps_files[part["xhtml"]] = xhtml_doc(part["title"], part_body, lang_tag, body_cls).encode("utf-8")

            spine_ids.append(f'part-{part["index"]}')
            for v in part["vols"]:
                spine_ids.append(v["anchor"])

            toc_tree.append({"label": part["title"], "href": part["xhtml"], "children": part_children})

        # 5. EPUB 3 Navigation Document (nav.xhtml) from unified toc_tree
        toc_heading = "总目录" if is_zh else "Contents"
        nav_body = (
            '<nav epub:type="toc" id="toc" class="toc-nav">\n'
            f"  <h1>{toc_heading}</h1>\n"
            "  <ol>\n"
            f"{_render_nav_lis(toc_tree, 4)}\n"
            "  </ol>\n"
            "</nav>\n"
            '<nav epub:type="landmarks" hidden="hidden">\n'
            "  <ol>\n"
            f'    <li><a epub:type="cover" href="cover.xhtml">{"封面" if is_zh else "Cover"}</a></li>\n'
            f'    <li><a epub:type="toc" href="nav.xhtml">{toc_heading}</a></li>\n'
            f'    <li><a epub:type="bodymatter" href="part-1.xhtml">{"正文" if is_zh else "Start Reading"}</a></li>\n'
            "  </ol>\n"
            "</nav>"
        )
        oebps_files["nav.xhtml"] = xhtml_doc(toc_heading, nav_body, lang_tag, body_cls).encode("utf-8")

        # 6. EPUB 2 NCX fallback (toc.ncx) from the exact same toc_tree (strict pre-order playOrder)
        ncx_counter = [0]
        ncx_xml = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">\n'
            "  <head>\n"
            f'    <meta name="dtb:uid" content="urn:uuid:{book_uuid}"/>\n'
            '    <meta name="dtb:depth" content="3"/>\n'
            '    <meta name="dtb:totalPageCount" content="0"/>\n'
            '    <meta name="dtb:maxPageNumber" content="0"/>\n'
            "  </head>\n"
            f"  <docTitle><text>{html.escape(book_title)}</text></docTitle>\n"
            "  <navMap>\n"
            f"{_render_ncx_points(toc_tree, ncx_counter, 4)}\n"
            "  </navMap>\n"
            "</ncx>\n"
        )
        oebps_files["toc.ncx"] = ncx_xml.encode("utf-8")

        # 7. Package Document (content.opf)
        manifest_items = [
            '    <item id="css" href="styles/book.css" media-type="text/css"/>',
            '    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
            '    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
            '    <item id="cover" href="cover.xhtml" media-type="application/xhtml+xml" properties="svg"/>',
            '    <item id="titlepage" href="titlepage.xhtml" media-type="application/xhtml+xml"/>',
            '    <item id="colophon" href="colophon.xhtml" media-type="application/xhtml+xml"/>',
            f'    <item id="cover-image" href="{cover_href}" media-type="image/jpeg" properties="cover-image"/>',
        ]
        for part in parts:
            manifest_items.append(
                f'    <item id="part-{part["index"]}" href="{part["xhtml"]}" media-type="application/xhtml+xml"/>'
            )
            for v in part["vols"]:
                manifest_items.append(
                    f'    <item id="{v["anchor"]}" href="{v["xhtml"]}" media-type="application/xhtml+xml"/>'
                )

        for idx, fname in enumerate(sorted(all_used_images), 1):
            jpg_path = image_map[fname]
            href = f"images/{jpg_path.name}"
            oebps_files[href] = jpg_path.read_bytes()
            manifest_items.append(f'    <item id="img-{idx:03d}" href="{href}" media-type="image/jpeg"/>')

        for idx, (href, d) in enumerate(sorted(all_used_diagrams.items()), 1):
            oebps_files[href] = Path(d["path"]).read_bytes()
            manifest_items.append(
                f'    <item id="diag-{idx:03d}" href="{href}" media-type="{d["media_type"]}"/>'
            )

        spine_items = []
        for sid in spine_ids:
            linear_attr = ' linear="no"' if sid == "cover" else ""
            spine_items.append(f'    <itemref idref="{sid}"{linear_attr}/>')

        opf_xml = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id" '
            f'xml:lang="{lang_tag}">\n'
            '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
            f'    <dc:identifier id="pub-id">urn:uuid:{book_uuid}</dc:identifier>\n'
            f"    <dc:title>{html.escape(book_title)}</dc:title>\n"
            f"    <dc:creator>{html.escape(book_author)}</dc:creator>\n"
            f"    <dc:language>{lang_tag}</dc:language>\n"
            f"    <dc:description>{html.escape(book_subtitle)}</dc:description>\n"
            "    <dc:rights>CC BY-NC-ND 4.0 (Unofficial noncommercial fan work)</dc:rights>\n"
            f'    <meta property="dcterms:modified">{modified_iso}</meta>\n'
            '    <meta name="cover" content="cover-image"/>\n'
            '    <meta property="schema:accessMode">textual</meta>\n'
            '    <meta property="schema:accessMode">visual</meta>\n'
            '    <meta property="schema:accessibilityFeature">tableOfContents</meta>\n'
            '    <meta property="schema:accessibilityFeature">alternativeText</meta>\n'
            '    <meta property="schema:accessibilityFeature">structuralNavigation</meta>\n'
            '    <meta property="schema:accessibilityHazard">none</meta>\n'
            "  </metadata>\n"
            "  <manifest>\n"
            f"{chr(10).join(manifest_items)}\n"
            "  </manifest>\n"
            '  <spine toc="ncx">\n'
            f"{chr(10).join(spine_items)}\n"
            "  </spine>\n"
            "</package>\n"
        )
        oebps_files["content.opf"] = opf_xml.encode("utf-8")

        container_xml = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
            "  <rootfiles>\n"
            '    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>\n'
            "  </rootfiles>\n"
            "</container>\n"
        )

        # Atomic write: build to sibling temp file, validate, then replace target
        out_path.parent.mkdir(parents=True, exist_ok=True)
        staged_path = out_path.with_suffix(".epub.tmp")
        with zipfile.ZipFile(staged_path, "w") as zf:
            mi = zipfile.ZipInfo("mimetype")
            mi.compress_type = zipfile.ZIP_STORED
            zf.writestr(mi, b"application/epub+zip")
            zf.writestr("META-INF/container.xml", container_xml.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
            for rel_path, payload in sorted(oebps_files.items()):
                comp = zipfile.ZIP_STORED if rel_path.endswith(".jpg") else zipfile.ZIP_DEFLATED
                zf.writestr(f"OEBPS/{rel_path}", payload, compress_type=comp)

        validate_epub(staged_path)
        os.replace(staged_path, out_path)

    return {
        "path": out_path,
        "size_mb": out_path.stat().st_size / 1048576,
        "images": total_images_count,
        "diagrams": len(all_used_diagrams),
        "tables": total_tables,
        "card_tables": total_cards,
        "lexicon_tables": total_lexicon,
        "footnotes": total_footnotes,
        "mermaids": total_mermaids,
    }


def validate_epub(epub_path: Path) -> None:
    """Strictly verify EPUB 3 archive, XML, manifest, links, diagrams, and TOC/NCX parity."""
    with zipfile.ZipFile(epub_path, "r") as zf:
        infos = zf.infolist()
        if not infos or infos[0].filename != "mimetype":
            raise ValueError(f"{epub_path.name}: 'mimetype' must be the first archive entry")
        if infos[0].compress_type != zipfile.ZIP_STORED:
            raise ValueError(f"{epub_path.name}: 'mimetype' must be stored uncompressed")
        if zf.read("mimetype") != b"application/epub+zip":
            raise ValueError(f"{epub_path.name}: invalid mimetype payload")

        names = set(zf.namelist())
        for req in ("META-INF/container.xml", "OEBPS/content.opf", "OEBPS/nav.xhtml", "OEBPS/toc.ncx"):
            if req not in names:
                raise ValueError(f"{epub_path.name}: missing required file {req}")

        opf_root = ET.fromstring(zf.read("OEBPS/content.opf"))
        ns_opf = {"opf": "http://www.idpf.org/2007/opf"}
        diag_count = 0
        img_count = 0
        for item in opf_root.findall(".//opf:manifest/opf:item", ns_opf):
            href = item.attrib["href"]
            if f"OEBPS/{href}" not in names:
                raise ValueError(f"{epub_path.name}: manifest entry missing in archive: {href}")
            if href.startswith("diagrams/"):
                diag_count += 1
            elif href.startswith("images/"):
                img_count += 1

        if img_count != 60:
            raise ValueError(f"{epub_path.name}: expected 60 images, found {img_count}")
        if diag_count != 19:
            raise ValueError(f"{epub_path.name}: expected 19 diagram SVGs, found {diag_count}")

        ids_by_doc: dict[str, set[str]] = {}
        xhtml_trees: dict[str, ET.Element] = {}
        for name in names:
            if name.endswith((".xhtml", ".xml", ".opf", ".ncx", ".svg")):
                root = ET.fromstring(zf.read(name))
                if name.startswith("OEBPS/") and name.endswith(".xhtml"):
                    rel = name[len("OEBPS/") :]
                    xhtml_trees[rel] = root
                    seen_ids: set[str] = set()
                    for el in root.iter():
                        if "id" in el.attrib:
                            eid = el.attrib["id"]
                            if eid in seen_ids:
                                raise ValueError(f"{epub_path.name}: duplicate id '{eid}' in {rel}")
                            seen_ids.add(eid)
                        tag = el.tag.split("}")[-1]
                        if tag == "pre" and el.text and ("flowchart " in el.text or "graph " in el.text):
                            raise ValueError(f"{epub_path.name}: raw Mermaid code block leaked into {rel}")
                        if tag == "figure":
                            child_tags = [c.tag.split("}")[-1] for c in el]
                            if "details" in child_tags:
                                raise ValueError(
                                    f"{epub_path.name}: <details> must not be inside <figure> in {rel}"
                                )
                            if "figcaption" in child_tags:
                                if child_tags.count("figcaption") > 1 or (
                                    child_tags[0] != "figcaption" and child_tags[-1] != "figcaption"
                                ):
                                    raise ValueError(
                                        f"{epub_path.name}: <figcaption> must be first or last child of <figure> in {rel}"
                                    )
                    ids_by_doc[rel] = seen_ids

        # Verify all internal links and images
        for rel, root in xhtml_trees.items():
            for el in root.iter():
                tag = el.tag.split("}")[-1]
                if tag == "img":
                    src = el.attrib.get("src", "")
                    if f"OEBPS/{src}" not in names:
                        raise ValueError(f"{epub_path.name}: broken img in {rel}: {src}")
                elif tag == "a":
                    href = el.attrib.get("href", "")
                    if not href or href.startswith(("http://", "https://", "mailto:")):
                        continue
                    target_doc, _, frag = href.partition("#")
                    target_doc = target_doc or rel
                    if target_doc not in ids_by_doc:
                        raise ValueError(f"{epub_path.name}: broken link target in {rel}: {href}")
                    if frag and frag not in ids_by_doc[target_doc]:
                        raise ValueError(f"{epub_path.name}: broken anchor in {rel}: {href}")

        # Verify nav.xhtml and toc.ncx have identical ordered targets and monotonic pre-order playOrder
        nav_root = xhtml_trees["nav.xhtml"]
        nav_hrefs: list[str] = []
        for nav in nav_root.iter():
            if nav.tag.endswith("}nav") and nav.attrib.get("id") == "toc":
                for a in nav.iter():
                    if a.tag.endswith("}a") and "href" in a.attrib:
                        nav_hrefs.append(a.attrib["href"])
        ncx_root = ET.fromstring(zf.read("OEBPS/toc.ncx"))
        ncx_hrefs: list[str] = []
        play_orders: list[int] = []
        for np in ncx_root.iter():
            if np.tag.endswith("}navPoint"):
                play_orders.append(int(np.attrib["playOrder"]))
                for child in np:
                    if child.tag.endswith("}content"):
                        ncx_hrefs.append(child.attrib["src"])
        if nav_hrefs != ncx_hrefs:
            raise ValueError(
                f"{epub_path.name}: nav.xhtml ({len(nav_hrefs)}) and toc.ncx ({len(ncx_hrefs)}) targets differ"
            )
        if play_orders != list(range(1, len(play_orders) + 1)):
            raise ValueError(f"{epub_path.name}: toc.ncx playOrder is not strictly monotonic 1..{len(play_orders)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("all", "zh", "en"), default="all", help="Edition to build")
    parser.add_argument("--out", type=Path, default=None, help="Custom output path (single --lang only)")
    parser.add_argument("--check", action="store_true", help="Print explicit validation status after build")
    parser.add_argument("--verify", type=Path, default=None, help="Validate an existing EPUB file without rebuilding")
    args = parser.parse_args()

    if args.verify is not None:
        target = args.verify.expanduser().resolve()
        validate_epub(target)
        print(f"Verified {target.name}: OK")
        return 0

    if args.out and args.lang == "all":
        parser.error("--out requires --lang zh or --lang en")

    targets: list[tuple[str, Path]] = []
    if args.lang in ("all", "zh"):
        targets.append(("zh", args.out.expanduser().resolve() if args.out else ZH_OUT_EPUB))
    if args.lang in ("all", "en"):
        targets.append(("en", args.out.expanduser().resolve() if args.out else EN_OUT_EPUB))

    for lang_code, out_path in targets:
        info = build_edition(lang_code, out_path)
        print(
            f"Built [{lang_code.upper()}] {info['path'].name} "
            f"({info['size_mb']:.2f} MiB · {info['images']} images · "
            f"{info['diagrams']} SVG diagrams · {info['tables']} tables "
            f"[{info['card_tables']} cards, {info['lexicon_tables']} lexicon] · "
            f"{info['footnotes']} pop-up footnotes)"
        )
        if args.check:
            print(f"Validated [{lang_code.upper()}] {info['path'].name}: OK")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
