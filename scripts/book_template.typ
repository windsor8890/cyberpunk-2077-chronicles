// 《赛博朋克2077编年史》实体出版与屏幕阅读兼宜排版模板（国际大 16 开：185mm × 260mm）
// Symmetric full-width print-book layout (left 22mm / right 22mm -> 141mm content column, 10.5pt 五号字) + native footnotes.
// Pure native Typst 0.15 — zero third-party packages, 100% offline reproducible.

// ==================== DESIGN TOKENS ====================
#let paper-bg = rgb("#FCFAF5")
#let paper-alt = rgb("#F4F1EA")
#let paper-ivory = rgb("#F6F4EE")
#let paper-dossier = rgb("#EFEBE1")
#let obsidian = rgb("#0B0D12")
#let obsidian-soft = rgb("#0D1017")
#let ink = rgb("#1C1917")
#let ink-2 = rgb("#3F3B37")
#let ink-muted = rgb("#726B63")
#let rule-col = rgb("#C9C3B8")
#let rule-fine = rgb("#DCD6CB")
#let crimson = rgb("#A61C3C")
#let cp-yellow = rgb("#FCEE0A")
#let cp-gold = rgb("#9A6B00")
#let amber-ink = rgb("#854D0E")

#let font-serif = ("Songti SC", "Georgia")
// Use a Latin face for prose without replacing Chinese punctuation or display fonts.
#let font-body = (
  (name: "Libertinus Serif", covers: "latin-in-cjk"),
  ..font-serif,
)
#let body-spacing = 20pt
#let body-leading = 10.5pt
#let font-kai = ("Kaiti SC", "Songti SC")
#let font-sans = ("PingFang SC", "Helvetica")
#let font-num = ("DIN", "DIN Alternate")
#let font-num-alt = ("DIN Alternate", "PingFang SC")
#let font-mono = ("PT Mono", "Menlo")

// Global state for running heads & chrome suppression
#let current-vol-head = state("current-vol-head", "")
#let suppress-chrome = state("suppress-chrome", false)
#let front-matter-mode = state("front-matter-mode", true)

// ==================== PRINT MARKERS (NO COLORED HTML PILLS) ====================
#let mk-canon = text(font: font-serif, size: 8.8pt, weight: 700, fill: crimson)[〔考〕]
#let mk-theory = text(font: font-serif, size: 8.8pt, weight: 700, fill: amber-ink)[〔推〕]
#let mk-open = text(font: font-serif, size: 8.8pt, weight: 700, fill: ink-muted)[〔未定〕]
#let mk-alt = text(font: font-serif, size: 8.8pt, weight: 700, fill: ink-muted)[〔宣发异文〕]

// ==================== SCREEN-STEADY SYMMETRIC RUNNING CHROME ====================
#let book-header() = context {
  if suppress-chrome.get() { return }
  let vol-txt = current-vol-head.get()
  if vol-txt == "" { return }
  block(width: 100%, stroke: (bottom: 0.45pt + rule-col), inset: (bottom: 1.8mm))[
    #grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      column-gutter: 4mm,
      text(font: font-sans, size: 6.8pt, tracking: 0.1em, fill: ink-muted)[《赛博朋克2077编年史》],
      text(font: font-sans, size: 6.8pt, tracking: 0.08em, fill: ink-muted)[#vol-txt],
    )
  ]
}

#let book-footer() = context {
  if suppress-chrome.get() { return }
  let fm = front-matter-mode.get()
  let disp = if fm {
    numbering("i", counter(page).get().first())
  } else {
    str(counter(page).get().first())
  }
  align(center)[
    #text(font: font-num-alt, size: 8.4pt, tracking: 0.1em, fill: ink-2)[#disp]
  ]
}

// ==================== BASE DOCUMENT SETUP ====================
#let init-book(doc) = {
  set document(
    title: "《赛博朋克2077编年史》（全彩概念插画版）",
    author: "Unofficial Fan Chronicle",
  )

  set page(
    width: 185mm,
    height: 260mm,
    margin: (top: 22mm, bottom: 21mm, left: 22mm, right: 22mm),
    fill: paper-bg,
    header-ascent: 6mm,
    footer-descent: 6.5mm,
    header: book-header(),
    footer: book-footer(),
  )

  // Front matter, plates and back cover keep their original fonts and spacing.
  set text(
    font: font-serif,
    size: 10.5pt,
    fill: ink,
    lang: "zh",
    region: "CN",
    fallback: true,
    costs: (widow: 100%, orphan: 100%),
  )

  set par(
    first-line-indent: 0pt,
    spacing: 17pt,
    leading: body-leading,
    justify: true,
  )

  // Native page-bottom footnotes replacing outer marginalia sidenotes
  set footnote(numbering: "1")
  set footnote.entry(
    separator: line(length: 38mm, stroke: 0.5pt + rule-col),
    gap: 3pt,
    clearance: 6mm,
    indent: 0pt,
  )
  show footnote.entry: it => {
    set text(font: font-sans, size: 8.0pt, fill: ink-muted)
    set par(first-line-indent: 0pt, leading: 5.2pt, spacing: 2.5pt, justify: true)
    it
  }

  show strong: it => text(weight: 700, fill: ink, it.body)
  show emph: set text(style: "italic", fill: ink-2)
  show raw: set text(font: font-mono, size: 8.8pt, fill: ink)
  show link: it => {
    set text(fill: ink)
    it
  }

  set heading(outlined: true, numbering: none)
  show heading.where(level: 1): it => {
    it
  }

  doc
}

// ==================== VECTOR BARCODE (DECORATIVE ARCHIVE MARK) ====================
#let archive-barcode(height-mm: 7mm) = {
  let widths = (1.4, 0.6, 2.0, 0.7, 0.7, 1.6, 0.5, 2.1, 0.8, 1.2, 0.6, 0.6, 1.8, 0.7, 1.3, 0.6, 2.2, 0.9, 0.5, 1.5, 0.7, 1.1)
  stack(
    dir: ltr,
    spacing: 1.05pt,
    ..widths.map(w => rect(width: w * 1pt, height: height-mm, fill: ink, stroke: none)),
  )
}

#let archive-barcode-light(height-mm: 6.5mm) = {
  let widths = (1.4, 0.6, 2.0, 0.7, 0.7, 1.6, 0.5, 2.1, 0.8, 1.2, 0.6, 0.6, 1.8, 0.7, 1.3, 0.6, 2.2, 0.9)
  stack(
    dir: ltr,
    spacing: 1.05pt,
    ..widths.map(w => rect(width: w * 1pt, height: height-mm, fill: rgb("#E7E5E4"), stroke: none)),
  )
}

// ==================== COVER B (SWISS ARCHIVAL HARDCOVER · 185×260mm) ====================
#let cover-b(img-path, stats-en) = {
  suppress-chrome.update(true)
  set page(width: 185mm, height: 260mm, margin: 0mm, fill: paper-ivory)

  stack(
    dir: ttb,
    spacing: 0pt,
    box(width: 185mm, height: 104mm, inset: (top: 12mm, left: 13mm, right: 13mm, bottom: 8mm))[
      #block(width: 100%, stroke: (bottom: 1.2pt + ink), inset: (bottom: 3mm))[
        #grid(
          columns: (1fr, auto),
          align: (left + horizon, right + horizon),
          [
            #box(width: 3mm, height: 3mm, fill: crimson, baseline: 0.4pt)
            #h(2.4mm)
            #text(font: font-mono, size: 6.1pt, tracking: 0.16em, fill: ink-2)[CHRONICLES OF CYBERPUNK \/\/ ARCHIVAL EDITION]
          ],
          text(font: font-mono, size: 6.1pt, tracking: 0.14em, fill: ink-muted)[DEC 2026 · v1.0],
        )
      ]

      #v(6mm)

      #grid(
        columns: (1fr, 44mm),
        column-gutter: 0mm,
        [
          #block(width: 100%, inset: (right: 7mm), stroke: (right: 0.6pt + rule-col))[
            #text(font: font-num-alt, size: 7.8pt, weight: 700, tracking: 0.2em, fill: crimson)[NIGHT CITY HISTORIOGRAPHY]
            #v(4mm)
            #stack(
              dir: ttb,
              spacing: 3mm,
              text(font: font-serif, size: 34pt, weight: 900, fill: ink, tracking: 0.04em)[赛博朋克],
              [
                #box(stroke: (bottom: 3pt + cp-yellow), inset: (bottom: 1pt))[
                  #text(font: font-num, size: 42pt, weight: 700, fill: ink)[2077]
                ]
                #h(2.5mm)
                #text(font: font-serif, size: 34pt, weight: 900, fill: ink, tracking: 0.04em)[编年史]
              ],
            )
            #v(5mm)
            #set par(first-line-indent: 0pt, leading: 3.8pt, spacing: 2pt, justify: false)
            #text(font: font-serif, size: 8.6pt, fill: ink-2, tracking: 0.04em)[
              夜之城兴衰、2077 断代书志与黑墙黄昏全录
            ]
            #linebreak()
            #text(font: font-serif, size: 7.6pt, fill: ink-muted)[
              主叙事止于 2077；附 2078 动画与 2079《高塔》尾声
            ]
          ]
        ],
        [
          #block(width: 100%, height: 67mm, inset: (left: 6.5mm))[
            #stack(
              dir: ttb,
              spacing: 1.5mm,
              text(font: font-num, size: 28pt, weight: 700, fill: ink)[1980s],
              [
                #text(font: font-num, size: 24pt, weight: 700, fill: crimson)[—]
                #text(font: font-num, size: 28pt, weight: 700, fill: ink)[2077]
              ],
            )
            #v(3mm)
            #set par(first-line-indent: 0pt, leading: 3.2pt, spacing: 0pt, justify: false)
            #text(font: font-mono, size: 5.5pt, tracking: 0.1em, fill: ink-muted)[#stats-en]
            #v(1fr)
            #block(width: 100%, stroke: (top: 0.6pt + rule-col), inset: (top: 2.8mm))[
              #set par(leading: 4.8pt, spacing: 0pt)
              #set text(font: font-sans, size: 6.4pt, fill: ink-2)
              #text(font: font-num-alt, weight: 700, fill: crimson)[I] #h(2.5mm) 纪年本纪（卷一—二）#linebreak()
              #text(font: font-num-alt, weight: 700, fill: crimson)[II] #h(2.2mm) 断代书志（卷三—八）#linebreak()
              #text(font: font-num-alt, weight: 700, fill: crimson)[III] #h(1.8mm) 人物列传（卷九）#linebreak()
              #text(font: font-num-alt, weight: 700, fill: crimson)[A] #h(2.4mm) 跨媒介正史档案
            ]
          ]
        ],
      )
    ],
    rect(width: 185mm, height: 1.2mm, fill: cp-yellow, stroke: none),
    rect(width: 185mm, height: 3.3mm, fill: obsidian, stroke: none),
    block(width: 185mm, height: 151.5mm)[
      #image(img-path, width: 185mm, height: 151.5mm, fit: "cover")
      #place(bottom + left)[
        #rect(
          width: 185mm,
          height: 18mm,
          fill: gradient.linear(rgb(11, 13, 18, 0), rgb(11, 13, 18, 225), angle: 90deg),
          stroke: none,
        )
      ]
      #place(bottom + left)[
        #block(width: 185mm, inset: (left: 13mm, right: 13mm, bottom: 5.5mm))[
          #grid(
            columns: (1fr, auto),
            align: (left + horizon, right + horizon),
            [
              #text(font: font-sans, size: 7.4pt, weight: 600, tracking: 0.14em, fill: white)[全彩概念插画版]
              #h(2.2mm)
              #text(font: font-num-alt, size: 7.6pt, weight: 700, tracking: 0.08em, fill: cp-yellow)[v1.0]
            ],
            text(font: font-mono, size: 5.6pt, tracking: 0.12em, fill: rgb("#D6D3D1"))[UNOFFICIAL FAN CHRONICLE · NON-COMMERCIAL · SCRIPTS MIT],
          )
        ]
      ]
    ],
  )
}

// ==================== FRONT MATTER ====================
#let half-title-page() = {
  pagebreak()
  suppress-chrome.update(true)
  set page(width: 185mm, height: 260mm, margin: (top: 22mm, bottom: 22mm, left: 22mm, right: 22mm), fill: paper-bg)
  front-matter-mode.update(true)
  counter(page).update(1)

  v(54mm)
  align(center)[
    #box(width: 14mm, stroke: (bottom: 0.5pt + rule-col), baseline: -2.5pt)
    #h(3mm)
    #text(font: font-mono, size: 6.4pt, tracking: 0.22em, fill: ink-muted)[NC \/\/ 2077]
    #h(3mm)
    #box(width: 14mm, stroke: (bottom: 0.5pt + rule-col), baseline: -2.5pt)

    #v(11mm)
    #text(font: font-serif, size: 22pt, weight: 900, tracking: 0.1em, fill: ink)[《赛博朋克2077编年史》]
    #v(3.5mm)
    #text(font: font-num-alt, size: 8.4pt, tracking: 0.24em, fill: ink-muted)[CHRONICLES OF NIGHT CITY · 1980S–2077]

    #v(9mm)
    #rect(width: 16mm, height: 1.8pt, fill: cp-yellow, stroke: (bottom: 0.6pt + ink))
    #v(7mm)

    #box(width: 112mm)[
      #set par(first-line-indent: 0pt, leading: 6.5pt, justify: false)
      #text(font: font-kai, size: 9.6pt, fill: ink-2)[
        借鉴传统纪传体史书规制，以“纪年本纪 · 2077 断代书志 · 人物列传 · 跨媒介附录”四编收束近百年黑暗未来正史与考据线索。
      ]
    ]

    #v(11mm)
    #text(font: font-sans, size: 7.4pt, tracking: 0.16em, fill: ink)[全彩概念插画版]
    #h(2mm) #text(fill: crimson)[·] #h(2mm)
    #text(font: font-num-alt, size: 7.6pt, weight: 700, fill: ink)[v1.0]
    #h(2mm) #text(fill: crimson)[·] #h(2mm)
    #text(font: font-sans, size: 7.4pt, tracking: 0.12em, fill: ink)[2026 年 12 月编定]
  ]
}

#let colophon-page(stats-line) = {
  pagebreak()
  suppress-chrome.update(true)
  set page(width: 185mm, height: 260mm, margin: (top: 22mm, bottom: 21mm, left: 22mm, right: 22mm), fill: paper-bg)

  [
    #v(14mm)
    #box(width: 6mm, height: 1.4pt, fill: crimson, baseline: -2.2pt)
    #h(2.5mm)
    #text(font: font-mono, size: 6.1pt, tracking: 0.2em, fill: ink-muted)[ARCHIVAL EDITION · COLOPHON]
  ]

  v(1fr)

  text(font: font-serif, size: 13.5pt, weight: 900, tracking: 0.06em, fill: ink)[《赛博朋克2077编年史》]
  v(1.2mm)
  text(font: font-num-alt, size: 7.4pt, tracking: 0.18em, fill: ink-muted)[CHRONICLES OF NIGHT CITY · 1980S–2077]
  v(4.5mm)

  block(width: 100%, stroke: (top: 1.3pt + ink, bottom: 1.3pt + ink), inset: (y: 4.8mm))[
    #set par(first-line-indent: 0pt, spacing: 0pt, leading: 5.4pt, justify: false)
    #grid(
      columns: (22mm, 1fr),
      row-gutter: 3.0mm,
      column-gutter: 3.5mm,
      text(font: font-sans, size: 7.6pt, weight: 600, fill: ink-muted)[版次信息],
      text(font: font-serif, size: 8.2pt, fill: ink-2)[全彩概念插画版 · v1.0（2026 年 12 月首编）],

      text(font: font-sans, size: 7.6pt, weight: 600, fill: ink-muted)[装帧开本],
      text(font: font-serif, size: 8.2pt, fill: ink-2)[国际大 16 开（185 mm × 260 mm）全幅对称通栏版式（五号字 10.5 pt，屏幕与纸本兼宜）],

      text(font: font-sans, size: 7.6pt, weight: 600, fill: ink-muted)[体例规模],
      text(font: font-serif, size: 8.2pt, fill: ink-2)[#stats-line],

      text(font: font-sans, size: 7.6pt, weight: 600, fill: ink-muted)[正史基准],
      text(font: font-serif, size: 8.2pt, fill: ink-2)[截至 2026 年 12 月。整合 #emph[Cyberpunk 2013 / 2020 / RED / CEMK]、游戏本体与《往日之影》（至 Patch 2.51）、《边缘行者》1–2 季及设定集漫画。],

      text(font: font-sans, size: 7.6pt, weight: 600, fill: ink-muted)[插画说明],
      text(font: font-serif, size: 8.2pt, fill: ink-2)[全书 60 幅概念插画由 AI 辅助生成并经人工按游戏与官方设定集校验（无官方 Logo、无水印、无明星肖像），仅供非商业同人视觉呈现。],

      text(font: font-sans, size: 7.6pt, weight: 600, fill: ink-muted)[授权协议],
      text(font: font-serif, size: 8.2pt, fill: ink-2)[#raw("scripts/") 工程脚本采用 #strong[MIT License]；正文、图版与成品 PDF 采用 #strong[CC BY-NC-ND 4.0]。],

      text(font: font-sans, size: 7.6pt, weight: 600, fill: ink-muted)[免责声明],
      text(font: font-serif, size: 8.2pt, fill: ink-2)[非官方非商业同人作品，与 CD PROJEKT RED 及 R. Talsorian Games 无任何隶属、授权或背书关系。严禁商用、印刷售卖或付费倒卖。],
    )
  ]

  v(5mm)
  grid(
    columns: (auto, 1fr),
    align: (left + bottom, right + bottom),
    archive-barcode(height-mm: 7mm),
    text(font: font-mono, size: 5.7pt, tracking: 0.12em, fill: ink-muted)[
      ARCHIVE REF: NC-2077-V10 #linebreak()
      github.com/windsor8890/cyberpunk-2077-chronicles
    ],
  )
}

#let editorial-note-page() = {
  pagebreak()
  suppress-chrome.update(false)
  current-vol-head.update("凡例与阅读指南")
  set page(
    width: 185mm,
    height: 260mm,
    margin: (top: 22mm, bottom: 21mm, left: 22mm, right: 22mm),
    fill: paper-bg,
    header: book-header(),
    footer: book-footer(),
  )

  v(9mm)
  block(width: 100%, stroke: (bottom: 1.2pt + ink), inset: (bottom: 2.6mm))[
    #grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      text(font: font-serif, size: 17pt, weight: 900, tracking: 0.24em, fill: ink)[凡 例],
      text(font: font-mono, size: 6.4pt, tracking: 0.16em, fill: ink-muted)[EDITORIAL NOTE],
    )
  ]
  v(6mm)

  let item(num, body) = {
    block(below: 4.8mm)[
      #grid(
        columns: (18mm, 1fr),
        column-gutter: 2.5mm,
        text(font: font-sans, size: 8.6pt, weight: 600, fill: crimson, tracking: 0.06em)[#num],
        {
          set par(first-line-indent: 0pt, leading: 7.8pt, justify: true)
          text(font: font-serif, size: 10.0pt, fill: ink)[#body]
        },
      )
    ]
  }

  item("一、体例")[全书借鉴传统纪传体规制，分为上编“纪年本纪”、中编“2077 断代书志”、下编“人物列传”与附录“跨媒介档案”四编十部。主叙事止于 2077 年，另收 2078 年动画线与《高塔》尾声之 2079 年纪事。]
  item("二、行文")[正文采用 141 mm 全幅对称通栏版心与五号字（10.5 pt）舒展行距，无首行缩进、以现代段间距区隔层次，兼顾屏幕连续阅读与纸本印制体验；一手文献与编校说明统一收束于页底脚注，以保正文流畅。]
  item("三、考据")[本书摒弃网页式高亮胶囊标签，改用传统史书校注记号区分正史与推论；凡遇双版本冲突（如 2023 年荒坂塔核爆），一律并以学术三线表对勘。]
  item("四、译名")[专有名词全书统一遵循官方简体中文译名；异译与旧译统一收束至附录 A.5 双栏双语术语辞典备查。]

  v(5mm)
  block(width: 100%, fill: paper-alt, stroke: (top: 1pt + ink, bottom: 0.6pt + rule-col), inset: (x: 4.8mm, y: 4.5mm))[
    #text(font: font-sans, size: 8.0pt, weight: 600, tracking: 0.14em, fill: ink)[本书校注与文献记号表]
    #v(3.2mm)
    #grid(
      columns: (22mm, 1fr),
      row-gutter: 2.8mm,
      column-gutter: 3mm,
      mk-canon, text(font: font-serif, size: 8.8pt, fill: ink-2)[官方正史、桌游规则书、游戏文本及官方公告可直证之史实。],
      mk-theory, text(font: font-serif, size: 8.8pt, fill: ink-2)[基于正史线索推导之社区主流考据假说，尚无官方定论。],
      mk-open, text(font: font-serif, size: 8.8pt, fill: ink-2)[官方尚未公布或仍有待客户端 / 设定集原件终核之细节。],
      text(font: font-num-alt, size: 8.2pt, weight: 700, fill: crimson)[1  2  3], text(font: font-serif, size: 8.8pt, fill: ink-2)[页底脚注索引，载明一手书目、页码、任务载体或版本日期。],
    )
  ]

  v(6.5mm)
  block(width: 100%, stroke: (bottom: 0.5pt + rule-col), inset: (bottom: 1.5mm))[
    #text(font: font-sans, size: 8.0pt, weight: 600, tracking: 0.16em, fill: ink-muted)[全书四编导览]
  ]
  v(3mm)
  grid(
    columns: (16mm, 1fr),
    row-gutter: 3mm,
    text(font: font-sans, size: 8.6pt, weight: 600, fill: crimson)[上编],
    text(font: font-serif, size: 9.2pt, fill: ink)[纪年本纪（卷一　百年兴衰本纪 · 卷二　黑墙黄昏本纪）],
    text(font: font-sans, size: 8.6pt, weight: 600, fill: crimson)[中编],
    text(font: font-serif, size: 9.2pt, fill: ink)[2077 断代书志（卷三至卷八：地缘 · 地理 · 巨企 · 帮派 · 科技 · 美学）],
    text(font: font-sans, size: 8.6pt, weight: 600, fill: crimson)[下编],
    text(font: font-serif, size: 9.2pt, fill: ink)[人物列传（卷九　群雄列传与阵营图谱）],
    text(font: font-sans, size: 8.6pt, weight: 600, fill: crimson)[附录],
    text(font: font-serif, size: 9.2pt, fill: ink)[跨媒介正史档案（年表 · 设定集 · 双栏双语辞典 · 索引）],
  )
}

#let book-toc-page() = {
  pagebreak()
  suppress-chrome.update(false)
  current-vol-head.update("目 录 // CONTENTS")
  set page(
    width: 185mm,
    height: 260mm,
    margin: (top: 22mm, bottom: 21mm, left: 22mm, right: 22mm),
    fill: paper-bg,
    header: book-header(),
    footer: book-footer(),
  )

  block(width: 100%, stroke: (bottom: 1.5pt + ink), inset: (bottom: 2.5mm))[
    #grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      text(font: font-serif, size: 19pt, weight: 900, tracking: 0.2em, fill: ink)[目 录],
      text(font: font-num-alt, size: 9pt, tracking: 0.22em, fill: ink-muted)[CONTENTS],
    )
  ]
  v(4.5mm)

  show outline.entry.where(level: 1): it => {
    v(4.2mm, weak: true)
    block(below: 1.5mm, stroke: (bottom: 0.7pt + ink), inset: (bottom: 1.2mm))[
      #link(it.element.location())[
        #grid(
          columns: (1fr, auto),
          text(font: font-serif, size: 9.6pt, weight: 900, fill: ink)[#it.body()],
          text(font: font-num-alt, size: 9.0pt, weight: 700, fill: crimson)[#it.page()],
        )
      ]
    ]
  }

  show outline.entry.where(level: 2): it => {
    block(below: 1.5mm, inset: (left: 3.5mm))[
      #link(it.element.location())[
        #grid(
          columns: (auto, 1fr, auto),
          column-gutter: 1.8mm,
          text(font: font-sans, size: 7.8pt, fill: ink-2)[#it.body()],
          align(bottom)[#box(width: 1fr, repeat(text(fill: rule-col, size: 6.5pt)[.]))],
          text(font: font-num-alt, size: 7.8pt, fill: ink-muted)[#it.page()],
        )
      ]
    ]
  }

  outline(title: none, depth: 2, target: heading.where(outlined: true))
}

// ==================== PART DIVIDER (FULL-BLEED OBSIDIAN) ====================
#let part-divider(roman, en-label, cn-title, era-range, epigraph, vols) = {
  suppress-chrome.update(true)
  pagebreak()
  set page(width: 185mm, height: 260mm, margin: 0mm, fill: obsidian-soft)

  place(top + right, dx: -14mm, dy: 30mm)[
    #text(font: "Georgia", size: 280pt, weight: 700, fill: rgb(252, 238, 10, 18))[#roman]
  ]

  box(width: 185mm, height: 260mm, inset: (top: 22mm, bottom: 21mm, left: 22mm, right: 22mm))[
    #block(width: 100%, stroke: (bottom: 0.5pt + rgb(214, 211, 209, 60)), inset: (bottom: 3mm))[
      #grid(
        columns: (1fr, auto),
        text(font: font-mono, size: 6pt, tracking: 0.18em, fill: rgb("#A8A29E"))[《赛博朋克2077编年史》],
        text(font: font-mono, size: 6pt, tracking: 0.18em, fill: rgb("#A8A29E"))[PART #roman \/\/ SECTION DIVIDER],
      )
    ]

    #v(52mm)
    #box(width: 9mm, height: 2pt, fill: cp-yellow, baseline: -2.2pt)
    #h(3mm)
    #text(font: font-mono, size: 7.2pt, tracking: 0.22em, fill: cp-yellow)[#en-label]
    #v(6mm)
    #text(font: font-serif, size: 30pt, weight: 900, tracking: 0.06em, fill: white)[#cn-title]
    #v(4mm)
    #text(font: font-num, size: 18pt, weight: 700, tracking: 0.08em, fill: rgb("#D6D3D1"))[#era-range]

    #v(12mm)
    #box(width: 118mm, stroke: (left: 1.8pt + rgb("#E11D48")), inset: (left: 4.5mm, y: 1mm))[
      #set par(first-line-indent: 0pt, leading: 6.8pt, justify: false)
      #text(font: font-kai, size: 9.9pt, fill: rgb("#E7E5E4"))[#epigraph]
    ]

    #v(1fr)
    #block(width: 100%, stroke: (top: 0.6pt + rgb(252, 238, 10, 120)), inset: (top: 5mm))[
      #grid(
        columns: (1fr, 1fr),
        column-gutter: 8mm,
        row-gutter: 4.5mm,
        ..vols.map(vol => [
          #text(font: font-num-alt, size: 8.2pt, weight: 700, tracking: 0.12em, fill: cp-yellow)[#vol.num]
          #v(1mm)
          #text(font: font-serif, size: 10pt, weight: 700, fill: white)[#vol.title]
          #v(1mm)
          #set par(first-line-indent: 0pt, leading: 3.8pt, justify: false)
          #text(font: font-sans, size: 6.7pt, fill: rgb("#A8A29E"))[#vol.desc]
        ]),
      )
    ]
  ]
}

// ==================== VOLUME OPENER (FULL-BLEED FRONTISPIECE + SYMMETRIC CHAPTER DROP) ====================
#let volume-opener(
  vol-label,
  vol-num-big,
  vol-cn-num,
  part-crumb,
  run-head-txt,
  title,
  subtitle,
  epigraph,
  coord-note,
  era-stamp,
  front-img,
  front-kicker,
  front-title,
  front-caption,
  anchor-id,
) = {
  // 1) Full-bleed Frontispiece plate (isolated page(...) avoids implicit break after chapter opener)
  page(width: 185mm, height: 260mm, margin: 0mm, fill: paper-alt, header: none, footer: none)[
    // The next page's running header reads the state at its top edge.
    #suppress-chrome.update(false)
    #current-vol-head.update(run-head-txt)
    #stack(
      dir: ttb,
      spacing: 0pt,
      box(width: 185mm, height: 192mm)[
        #image(front-img, width: 185mm, height: 192mm, fit: "cover")
      ],
      box(width: 185mm, height: 68mm, fill: paper-alt, inset: (top: 8.5mm, bottom: 11mm, left: 22mm, right: 22mm))[
        #text(font: font-mono, size: 6.2pt, tracking: 0.18em, fill: crimson)[#front-kicker]
        #v(2mm)
        #text(font: font-serif, size: 11.4pt, weight: 700, fill: ink)[#front-title]
        #v(2.4mm)
        #set par(first-line-indent: 0pt, leading: 6.2pt, justify: false)
        #text(font: font-kai, size: 8.8pt, fill: ink-2)[#front-caption]
        #v(1fr)
        #block(width: 100%, stroke: (top: 0.45pt + rule-col), inset: (top: 1.8mm))[
          #text(font: font-mono, size: 5.3pt, tracking: 0.12em, fill: ink-muted)[AI-ASSISTED CONCEPT ILLUSTRATION · NON-OFFICIAL ARCHIVE · #vol-label]
        ]
      ],
    )
  ]

  // 2) Symmetric Full-Width Chapter Drop (flows directly into body prose with zero forced break)
  set par(spacing: body-spacing)
  counter(footnote).update(0)

  // Zero-footprint outline anchor for volume start
  place(top + left, box(width: 0pt, height: 0pt, hide[#heading(level: 1, outlined: true)[#title] #label(anchor-id)]))

  v(10mm)
  block(width: 100%, stroke: (bottom: 1.4pt + ink), inset: (bottom: 4.2mm))[
    #grid(
      columns: (1fr, auto),
      align: (left + horizon, right + horizon),
      text(font: font-mono, size: 6.2pt, tracking: 0.18em, fill: crimson)[#part-crumb],
      text(font: font-num, size: 13pt, weight: 700, tracking: 0.04em, fill: crimson)[#era-stamp],
    )
    #v(2.8mm)
    #box(stroke: (bottom: 2.8pt + cp-yellow), inset: (bottom: 0.8mm))[
      #text(font: font-num, size: 42pt, weight: 700, fill: ink)[#vol-num-big]
    ]
    #h(3.5mm)
    #text(font: font-serif, size: 10.5pt, tracking: 0.22em, fill: ink-muted)[#vol-cn-num]
    #v(2.8mm)
    #text(font: font-serif, size: 21pt, weight: 900, fill: ink, tracking: 0.03em)[#title]
    #if subtitle != "" [
      #v(1.8mm)
      #text(font: font-sans, size: 8.2pt, fill: ink-muted, tracking: 0.03em)[#subtitle]
    ]
  ]
  v(1.4pt)
  rect(width: 100%, height: 0.45pt, fill: ink, stroke: none)

  v(5mm)

  // Borderless literary Kaiti epigraph
  if epigraph != [] and epigraph != "" {
    block(width: 100%, stroke: (left: 1.5pt + crimson), inset: (left: 4mm, y: 1mm), below: 6mm)[
      #set par(first-line-indent: 0pt, leading: 7.0pt, justify: false)
      #text(font: font-kai, size: 9.8pt, fill: ink-2)[#epigraph]
    ]
  }

  // Compact metadata strip replacing right-margin coord note (hidden when empty)
  if coord-note != [] and coord-note != "" {
    block(
      width: 100%,
      fill: paper-alt,
      stroke: (top: 0.5pt + rule-col, bottom: 0.5pt + rule-col),
      inset: (x: 3.8mm, y: 2.6mm),
      below: 7.5mm,
    )[
      #grid(
        columns: (auto, 1fr),
        column-gutter: 3mm,
        align: (left + top, left + top),
        text(font: font-sans, size: 8.0pt, weight: 600, tracking: 0.08em, fill: crimson)[编年坐标],
        {
          set par(first-line-indent: 0pt, leading: 5.4pt, spacing: 2.5pt, justify: true)
          text(font: font-sans, size: 8.2pt, fill: ink-muted)[#coord-note]
        },
      )
    ]
  }
}

// Only the reading text should inherit the Latin font and larger paragraph gap.
#let volume-body(body) = {
  set text(font: font-body)
  set par(spacing: body-spacing)
  body
}

// ==================== DROP CAP PARAGRAPH ====================
#let dropcap-para(first-ch, rest) = {
  block(below: body-spacing)[
    #grid(
      columns: (auto, 1fr),
      column-gutter: 2.8mm,
      align: (left + top, left + top),
      box(inset: (top: 1.5pt))[
        #text(font: font-serif, size: 38pt, weight: 900, fill: crimson)[#first-ch]
      ],
      {
        set par(first-line-indent: 0pt, spacing: body-spacing, leading: body-leading, justify: true)
        rest
      },
    )
  ]
}

// ==================== SECTION HEADINGS ====================
#let sec-h2(num-txt, title-txt, year: none, outline-txt: none) = {
  let o-txt = if outline-txt != none {
    outline-txt
  } else if num-txt != "" {
    num-txt + " " + title-txt
  } else {
    title-txt
  }
  v(18pt, weak: true)
  block(width: 100%, sticky: true, breakable: false, below: 9pt, stroke: (bottom: 0.85pt + ink), inset: (bottom: 2mm))[
    #place(top + left, box(width: 0pt, height: 0pt, hide[#heading(level: 2, outlined: true)[#o-txt]]))
    #grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      column-gutter: 3mm,
      [
        #if num-txt != "" [
          #text(font: font-num, size: 15pt, weight: 700, fill: crimson)[#num-txt]
          #h(2.4mm)
        ]
        #text(font: font-sans, size: 13pt, weight: 600, fill: ink)[#title-txt]
      ],
      if year != none {
        text(font: font-num, size: 12.5pt, weight: 700, fill: crimson, tracking: 0.03em)[#year]
      },
    )
  ]
}

#let sec-h3(title-txt) = {
  v(22pt, weak: true)
  block(width: 100%, sticky: true, breakable: false, below: 15pt)[
    #box(width: 3mm, height: 1.6pt, fill: cp-gold, baseline: -2.6pt)
    #h(2mm)
    #text(font: font-sans, size: 11.2pt, weight: 600, fill: ink)[#title-txt]
  ]
}

#let sec-h4(title-txt) = {
  v(18pt, weak: true)
  block(width: 100%, sticky: true, breakable: false, below: 13pt)[
    #text(font: font-sans, size: 10.5pt, weight: 500, fill: ink-2)[#title-txt]
  ]
}

// ==================== GALLERY PLATE (FULL 141mm WIDTH) ====================
#let gallery-plate(img-path, fig-id, caption) = {
  block(width: 100%, breakable: false, above: 12pt, below: 13pt)[
    #image(img-path, width: 100%, height: 74mm, fit: "cover")
    #v(2mm)
    #block(width: 100%, stroke: (top: 0.45pt + rule-col), inset: (top: 1.6mm))[
      #grid(
        columns: (17mm, 1fr),
        column-gutter: 2.6mm,
        text(font: font-sans, size: 7.3pt, weight: 600, tracking: 0.06em, fill: ink)[#fig-id],
        {
          set par(first-line-indent: 0pt, leading: 6pt, justify: false)
          text(font: font-kai, size: 8.5pt, fill: ink-2)[#caption]
        },
      )
    ]
  ]
}

// ==================== ARCHIVAL DOSSIER INSET (REPLACES BLOCKQUOTES) ====================
#let dossier-box(kicker, title, body, split: false) = {
  block(
    width: 100%,
    breakable: split,
    above: 11pt,
    below: 12pt,
    fill: paper-dossier,
    stroke: (top: 1.4pt + ink, bottom: 0.8pt + ink),
    inset: (x: 5mm, top: 4.5mm, bottom: 4.2mm),
  )[
    #set par(spacing: 2pt)
    #if kicker != "" [
      #text(font: font-mono, size: 6.3pt, tracking: 0.14em, fill: crimson)[#kicker]
      #v(3mm)
    ]
    #if title != "" [
      #text(font: font-sans, size: 9.4pt, weight: 600, fill: ink)[#title]
      #v(3.5mm)
    ]
    #set par(first-line-indent: 0pt, spacing: 12pt, leading: 8pt, justify: true)
    #set text(font: font-serif, size: 9.3pt, fill: ink-2)
    #body
  ]
}

// ==================== HANGING ENTRY LIST (REPLACES MARKDOWN BULLETS) ====================
#let entry-item(marker, body) = {
  block(width: 100%, below: 14pt, breakable: true)[
    #grid(
      columns: (auto, 1fr),
      column-gutter: 2.6mm,
      move(
        dy: if marker == "—" { 0pt } else { 1.05pt },
        text(font: font-num-alt, size: 8.2pt, weight: 700, fill: crimson)[#marker],
      ),
      {
        set par(first-line-indent: 0pt, spacing: 6pt, leading: 9.5pt, justify: true)
        text(font: font-body, size: 10pt, fill: ink)[#body]
      },
    )
  ]
}

// ==================== ACADEMIC BOOKTABS THREE-LINE TABLE (NATIVELY BREAKABLE) ====================
#let booktabs-table(cols, headers, rows, caption: none) = {
  block(width: 100%, breakable: true, above: 12pt, below: 13pt)[
    #if caption != none [
      #block(sticky: true, below: 2.2mm)[
        #text(font: font-sans, size: 8.8pt, weight: 600, fill: ink)[#caption]
      ]
    ]
    #set par(first-line-indent: 0pt, spacing: 0pt, leading: 6pt, justify: false)
    #set text(font: font-serif, size: 8.3pt, fill: ink)
    #table(
      columns: cols,
      align: left + top,
      stroke: (x, y) => (
        top: if y == 0 { 1.3pt + ink } else if y == 1 { 0.7pt + ink } else { 0.35pt + rule-fine },
        bottom: if y == rows.len() { 1.1pt + ink } else { none },
        left: none,
        right: none,
      ),
      fill: (_, y) => if y == 0 { paper-alt } else { none },
      inset: if cols.len() >= 7 { 1.4mm } else if cols.len() == 6 {
        (x: 1.5mm, y: 2.1mm)
      } else { 2.1mm },
      table.header(..headers.map(h => text(font: font-sans, size: 8.0pt, weight: 600, fill: ink)[#h])),
      // Keep each record intact, while allowing the table to break between rows.
      ..rows.flatten().map(it => table.cell(breakable: false)[#it]),
    )
  ]
}

// ==================== PRINT-INK INFOGRAPHIC (3x PNG MERMAID) ====================
#let infographic-block(img-path, fig-num, title, max-h: 118mm) = {
  block(width: 100%, breakable: false, above: 12pt, below: 13pt)[
    #block(width: 100%, stroke: (top: 0.9pt + ink, bottom: 0.45pt + rule-col), inset: (top: 2.2mm, bottom: 2mm))[
      #grid(
        columns: (1fr, auto),
        align: (left + bottom, right + bottom),
        [
          #text(font: font-num-alt, size: 7.8pt, weight: 700, fill: crimson)[#fig-num]
          #h(2mm)
          #text(font: font-sans, size: 8.2pt, weight: 600, fill: ink)[#title]
        ],
        text(font: font-mono, size: 5.8pt, tracking: 0.12em, fill: ink-muted)[PRINT-INK INFOGRAPHIC],
      )
      #v(2mm)
      #box(width: 100%, fill: paper-alt, inset: 2mm)[
        #align(center)[
          #image(img-path, width: 137mm, height: max-h, fit: "contain")
        ]
      ]
    ]
  ]
}

// ==================== TWO-COLUMN PRINT LEXICON (APPENDIX A.5) ====================
#let lexicon-section(outline-title, body) = {
  pagebreak()
  suppress-chrome.update(false)

  block(width: 100%, stroke: (bottom: 1.3pt + ink), inset: (bottom: 2.2mm), below: 3.8mm)[
    #place(top + left, box(width: 0pt, height: 0pt, hide[#heading(level: 2, outlined: true)[#outline-title]]))
    #grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      text(font: font-serif, size: 15pt, weight: 900, fill: ink)[双语术语辞典],
      text(font: font-mono, size: 6.2pt, tracking: 0.14em, fill: ink-muted)[APPENDIX A.5 · TWO-COLUMN LEXICON],
    )
  ]

  {
    set text(font: font-serif, size: 8.5pt, fill: ink-2)
    set par(first-line-indent: 0pt, spacing: 4.5pt, leading: 5.5pt, justify: true)
    columns(2, gutter: 7.5mm)[#body]
  }
  pagebreak()
}

#let lexicon-cat(title) = {
  v(4.8pt, weak: true)
  block(
    width: 100%,
    sticky: true,
    below: 3.2pt,
    stroke: (top: 0.8pt + ink, bottom: 0.4pt + rule-col),
    inset: (y: 1.2mm),
  )[
    #text(font: font-sans, size: 7.7pt, weight: 600, tracking: 0.05em, fill: crimson)[#title]
  ]
}

#let lex-entry(zh, en, desc) = {
  block(width: 100%, below: 4.0pt, breakable: false, inset: (left: 2.2mm))[
    #set par(first-line-indent: -2.2mm, spacing: 0pt, leading: 4.6pt, justify: true)
    #text(font: font-sans, size: 7.8pt, weight: 600, fill: ink)[#zh]
    #h(1.2mm)
    #text(font: font-serif, size: 7.4pt, style: "italic", fill: ink-muted)[#en]
    #h(1.5mm)
    #text(font: font-serif, size: 7.7pt, fill: ink-2)[#desc]
  ]
}

// ==================== MINIMALIST DARK BACK COVER (USER CONFIRMED) ====================
#let back-cover(qr-path, stats-line) = {
  suppress-chrome.update(true)
  pagebreak()
  set page(width: 185mm, height: 260mm, margin: 0mm, fill: obsidian)

  stack(
    dir: ttb,
    spacing: 0pt,
    rect(width: 185mm, height: 2mm, fill: cp-yellow, stroke: none),
    box(width: 185mm, height: 258mm, inset: (top: 24mm, bottom: 21mm, left: 22mm, right: 22mm))[
      #grid(
        columns: (1fr, auto),
        text(font: font-mono, size: 6pt, tracking: 0.2em, fill: rgb("#A8A29E"))[CHRONICLES OF NIGHT CITY],
        text(font: font-mono, size: 6pt, tracking: 0.2em, fill: cp-yellow)[EDITION 2026.12 · v1.0],
      )

      #v(46mm)

      #box(width: 120mm, stroke: (left: 2pt + rgb("#E11D48")), inset: (left: 5mm, y: 1.5mm))[
        #set par(first-line-indent: 0pt, leading: 7.5pt, justify: false)
        #text(font: font-kai, size: 11.5pt, fill: white)[
          “高科技，低生活；风格凌驾于实质之上。”
        ]
      ]

      #v(8mm)
      #box(width: 128mm)[
        #set par(first-line-indent: 0pt, spacing: 7pt, leading: 6.6pt, justify: true)
        #text(font: font-serif, size: 9pt, fill: rgb("#D6D3D1"))[
          本书以传统纪传体四编结构梳理近百年《赛博朋克》黑暗未来正史：自 1980 年代冷战变轨、大崩溃与四次公司战争起笔，历经 2023 年荒坂塔核爆与红潮重构，定格 2077 年夜之城之六维断代截面，并为跨时代人物立传成谱，附录系统归档近四十年跨媒介文献与双语辞典。
        ]
      ]

      #v(8mm)
      #text(font: font-sans, size: 7.2pt, tracking: 0.08em, fill: rgb("#A8A29E"))[#stats-line]

      #v(1fr)

      #block(width: 100%, stroke: (top: 0.6pt + rgb(214, 211, 209, 80)), inset: (top: 6mm))[
        #grid(
          columns: (28mm, 1fr),
          column-gutter: 6mm,
          align: (left + horizon, left + horizon),
          box(fill: paper-bg, inset: 2mm, radius: 1pt)[
            #image(qr-path, width: 24mm, height: 24mm)
          ],
          [
            #text(font: font-sans, size: 7.4pt, weight: 600, tracking: 0.08em, fill: white)[扫码访问项目仓库 · 全彩概念插画版 v1.0]
            #v(1.6mm)
            #text(font: font-mono, size: 6.4pt, tracking: 0.04em, fill: cp-yellow)[github.com/windsor8890/cyberpunk-2077-chronicles]
            #v(2.6mm)
            #set par(first-line-indent: 0pt, leading: 4.5pt, justify: false)
            #text(font: font-serif, size: 6.5pt, fill: rgb("#A8A29E"))[
              非官方非商业同人考据作品，与 CD PROJEKT RED 及 R. Talsorian Games 无关。全书 60 幅概念插画为 AI 辅助生成并经人工校验；脚本按 MIT 开源，图文遵循 CC BY-NC-ND 4.0，免费分享、严禁商用。
            ]
          ],
        )
      ]

      #v(5mm)
      #grid(
        columns: (auto, 1fr),
        align: (left + bottom, right + bottom),
        archive-barcode-light(height-mm: 5.5mm),
        text(font: font-mono, size: 5.5pt, tracking: 0.14em, fill: rgb("#78716C"))[
          NC-2077-V10 · FREE TO READ · DO NOT RESELL
        ],
      )
    ],
  )
}
