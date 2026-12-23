// English reading edition • 185 × 260 mm. The Chinese template is independent.
#let paper = rgb("#fcfaf5")
#let ivory = rgb("#f4f1ea")
#let wash = rgb("#efebe1")
#let ink = rgb("#16171a")
#let soft = rgb("#3f3b37")
#let gray = rgb("#645f58")
#let rule = rgb("#cdc6ba")
#let fine = rgb("#dfd8cc")
#let ruby = rgb("#a61c3c")
#let ochre = rgb("#9a6b00")
#let yellow = rgb("#fcee0a")
#let serif = "Libertinus Serif"
#let sans = "Helvetica Neue"
#let din = "DIN Alternate"
#let mono = "PT Mono"
#let micro(s, size: 7.3pt, col: gray, face: sans, tracking: 0.11em) = {
  text(font: face, size: size, weight: "medium", tracking: tracking,
       hyphenate: false, fill: col, s)
}
#let pair(l, r) = grid(columns: (1fr, auto), column-gutter: 3mm,
                      align: (left + horizon, right + horizon), l, r)
#let running(title) = block(width: 100%, inset: (bottom: 5pt), stroke: (bottom: 0.5pt + rule))[
  #set par(justify: false)
  #pair(micro("CHRONICLES OF CYBERPUNK 2077"), micro(upper(title), size: 6.8pt, tracking: 0.08em))
]
#let folio = context align(center, text(font: din, size: 9pt, fill: black, counter(page).display()))
#let edition(doc) = {
  set document(title: "Chronicles of Cyberpunk 2077 — Illustrated Edition",
    author: "Unofficial Fan Chronicle", description: "English edition, v1.0. An illustrated history of Night City.",
    keywords: ("Cyberpunk 2077", "Night City", "chronology", "English", "v1.0"))
  set page(width: 185mm, height: 260mm,
    margin: (left: 22mm, right: 22mm, top: 22mm, bottom: 21mm),
    fill: paper, header-ascent: 6mm, footer-descent: 6mm, footer: folio, numbering: "1")
  set text(font: serif, size: 11pt, fill: ink, lang: "en", region: "US",
    hyphenate: auto, costs: (widow: 100%, orphan: 100%))
  set par(first-line-indent: 0pt, leading: 6.8pt, spacing: 12pt, justify: true)
  set footnote(numbering: "1")
  set footnote.entry(separator: line(length: 38mm, stroke: 0.5pt + rule),
    clearance: 4.5mm, gap: 3pt, indent: 0pt)
  show footnote.entry: it => {
    set text(font: sans, size: 8.1pt, fill: gray)
    set par(leading: 4pt, spacing: 3pt, justify: false)
    it
  }
  set heading(numbering: none)
  doc
}

// All contents entries and bookmarks point to the numbered text page.
#let contents(n, entries) = {
  let dense = entries.len() > 3
  let rowheight = if dense { 4.9mm } else { 6mm }
  set text(hyphenate: false)
  set par(justify: false, leading: 2pt, spacing: 0pt)
  block(width: 100%, below: 0pt, stroke: (bottom: 1.35pt + ink), inset: (bottom: 2.4mm))[
    #pair(text(size: 23pt, weight: "bold")[Contents],
          micro("0" + str(n) + "    /    03", face: mono, col: ruby, size: 8pt))
  ]
  v(if dense { 5mm } else { 6mm })
  for (i, group) in entries.enumerate() {
    if i > 0 { v(1fr) }
    let (anchor, number, title, sections) = group
    block(breakable: false, width: 100%, above: 0pt, below: 0pt)[
      #block(below: 1.7mm, stroke: (bottom: 0.6pt + ink), inset: (bottom: 1.4mm), width: 100%)[
        #context link(label(anchor), grid(
          columns: (11mm, 1fr, auto), align: (left + horizon, left + horizon, right + horizon),
          text(font: din, size: 13pt, fill: ruby, weight: 700, number),
          text(font: serif, size: 12pt, weight: 700, title),
          text(font: din, size: 11pt, fill: ruby, str(counter(page).at(label(anchor)).first())),
        ))
      ]
      #for (num, title) in sections {
        let ref = label("sec-" + num)
        block(breakable: false, width: 100%, height: rowheight, spacing: 0pt)[
          #context link(ref, grid(
            columns: (11mm, auto, 1fr, 8mm), align: (left + horizon, left + horizon, left + horizon, right + horizon),
            text(font: din, size: 8.7pt, fill: gray, num),
            text(font: sans, size: if title.len() > 75 { 8.05pt } else { 8.55pt }, fill: soft, title),
            block(width: 100%, inset: (left: 2.5mm), line(length: 100%, stroke: (paint: rule, thickness: 0.4pt, dash: "dotted"))),
            text(font: din, size: 9.2pt, fill: soft, str(counter(page).at(ref).first())),
          ))
        ]
      }
    ]
  }
  v(1fr)
}

#let frontispiece(vol, name, path, alt, ident, caption, height: 184mm) = {
  page(width: 185mm, height: 260mm, margin: 0mm, fill: ivory, header: none, footer: none)[
    #metadata(ident) #label("plate-" + ident)
    #set par(spacing: 0pt, leading: 5pt, justify: false)
    #stack(dir: ttb, spacing: 0pt,
      image(path, width: 185mm, height: height, fit: "cover", alt: alt),
      block(width: 185mm, height: 260mm - height, inset: (top: 9mm, x: 22mm, bottom: 11mm))[
        #pair(micro("FRONTISPIECE    /    " + vol, face: mono, size: 7.1pt, col: ruby),
          micro("FIG. " + ident, face: mono, size: 7.1pt))
        #v(4.5mm)
        #text(size: 16pt, weight: "bold", name)
        #v(3.2mm)
        #text(size: 10.5pt, style: "italic", fill: soft, caption)
        #if vol == "APPENDIX A" {
          v(10mm)
          pair(micro("PLATE INDEX    /    LEFT TO RIGHT, TOP TO BOTTOM", col: ruby, size: 7.1pt), micro("PAGE", size: 6.5pt))
          v(3.8mm)
          for (i, entry) in (
            ("1.5", "After the bombing of Arasaka Tower"),
            ("2.2", "Tarot in Night City"),
            ("3.5", "The Crystal Palace"),
            ("4.3", "Inside Dogtown"),
            ("5.2", "Arasaka architecture"),
            ("6.3", "A nomad convoy in the Badlands"),
            ("7.4", "The Blackwall"),
            ("8.3", "The four styles"),
            ("9.1", "Street legends"),
          ).enumerate() {
            let loc = label("plate-" + entry.first())
            block(width: 100%, inset: (y: 2.05mm), stroke: (top: 0.4pt + rule), spacing: 0pt)[
              #context link(loc, grid(
                columns: (15mm, 20mm, 1fr, auto), align: left + horizon,
                micro("0" + str(i + 1), size: 7pt, col: gray),
                text(font: din, size: 9pt, fill: ruby, entry.first()),
                text(size: 10pt, entry.last()),
                text(font: din, size: 9pt, str(counter(page).at(loc).first())),
              ))
            ]
          }
        }
        #v(1fr)
        #block(width: 100%, stroke: (top: 0.45pt + rule), inset: (top: 2.3mm))[
          #pair(micro("AI-ASSISTED CONCEPT ILLUSTRATION", size: 6.3pt), micro("UNOFFICIAL ARCHIVE", size: 6.3pt))
        ]
      ],
    )
  ]
}

#let volume(id, num, title, part, period, epi, coord) = {
  counter(footnote).update(0)
  set par(justify: false, leading: 6pt, spacing: 0pt)
  set text(hyphenate: false)
  show heading.where(level: 1): it => {
    block(width: 100%, above: 0pt, below: 0pt, inset: (top: 7mm, bottom: 4mm),
           stroke: (bottom: 1.35pt + ink))[
      #pair(micro(part, col: ruby, size: 7.3pt, face: mono),
        text(font: din, size: 12.7pt, fill: ruby, period))
      #v(4.3mm)
      #box(stroke: (bottom: 2.7pt + yellow), inset: (bottom: 0.8mm))[
        #text(font: "DIN", size: 38pt, weight: 700, num)
      ]
      #v(4.5mm)
      #let short = title.replace(regex(" [(][0-9s–]+[)]$"), "")
      #let long = if num == "A" { [Books, Games, Anime, #linebreak() and Bilingual Glossary] } else { short }
      #text(font: serif, weight: 700, size: if short.len() > 28 { 22.5pt } else { 25pt }, long)
    ]
  }
  let entry = (if num == "A" { "Appendix A" } else { "Volume " + num }) + ": " + title
  [#heading(level: 1, outlined: true, entry) #label(id)]
  v(2pt)
  line(length: 100%, stroke: 0.48pt + ink)
  v(5mm)
  if epi != [] {
    block(width: 100%, stroke: (left: 1.55pt + ruby), inset: (left: 4mm, y: 0.8mm), above: 0pt, below: 4mm)[
      #set par(leading: 5.8pt)
      #text(font: serif, style: "italic", size: 11.5pt, fill: soft, epi)
    ]
  }
  if coord != [] {
    block(width: 100%, above: 3.6mm, below: 4mm, inset: (x: 3.3mm, y: 2.8mm), fill: ivory,
          stroke: (top: 0.45pt + rule, bottom: 0.45pt + rule))[
      #set par(leading: 4.6pt)
      #grid(columns: (auto, 1fr), column-gutter: 3.5mm,
        micro("CHRONOLOGY", size: 7.3pt, col: ruby),
        text(font: sans, size: 8.7pt, fill: soft, coord))
    ]
  }
}

#let section(num, name, era: "") = {
  set par(justify: false, leading: 4pt)
  set text(hyphenate: false)
  show heading.where(level: 2): it => block(width: 100%, above: 24pt, below: 12pt, breakable: false,
    sticky: true, stroke: (bottom: 0.85pt + ink), inset: (bottom: 2mm))[
    #grid(columns: (auto, 1fr, auto), column-gutter: 2.8mm, align: left + top,
      text(font: din, size: 14.3pt, fill: ruby, num),
      text(font: sans, size: 13pt, weight: 650, fill: ink, name),
      text(font: din, size: 12.4pt, fill: ruby, era))
  ]
  let entry = num + " " + name.replace("\u{a0}", " ") + if era != "" { " (" + era + ")" } else { "" }
  [#heading(level: 2, outlined: true, entry) #label("sec-" + num)]
}

#let subhead(body, small: false) = {
  set par(leading: 4.6pt, justify: false)
  set text(hyphenate: false)
  block(sticky: true, breakable: false, above: if small { 14pt } else { 18pt },
        below: if small { 7.5pt } else { 9pt }, width: 100%)[
    #grid(columns: (auto, 1fr), column-gutter: 2.2mm,
      block(width: if small { 2.3mm } else { 3.8mm }, height: 1.7pt, above: 3.1pt,
            fill: if small { rule } else { ochre }),
      text(font: sans, weight: if small { 550 } else { 650 },
           size: if small { 10.3pt } else { 11.25pt }, body))
  ]
}
#let plate(path, alt, ident, caption) = {
  block(width: 100%, breakable: false, above: 12pt, below: 12pt)[
    #set par(spacing: 0pt, leading: 4.5pt, justify: false)
    #image(path, width: 100%, alt: alt) #label("plate-" + ident)
    #v(2.2mm)
    #block(width: 100%, stroke: (top: 0.45pt + rule), inset: (top: 1.9mm))[
      #grid(columns: (17mm, 1fr), column-gutter: 2mm,
        micro("FIG. " + ident, col: ink, size: 7.55pt, tracking: 0.05em),
        text(font: serif, size: 9.4pt, style: "italic", fill: soft, caption))
    ]
  ]
}

#let source(url, body) = link(url, underline(stroke: 0.45pt + rgb("#bb958b"), offset: 1.8pt, body))
#let crossref(id, body) = link(label(id), text(fill: ruby, weight: "semibold", body))
#let badge(name) = text(font: sans, size: 0.79em, weight: "bold", tracking: 0.035em,
  hyphenate: false, fill: if name == "CANON" { ruby } else if name == "THEORY" { ochre } else { gray }, name)
#let note(body) = {
  block(width: 100%, above: 12pt, below: 12pt, inset: (left: 10pt),
        stroke: (left: 1.6pt + ruby))[
    #set text(size: 9.3pt, fill: gray)
    #set par(leading: 5pt, spacing: 7pt, justify: false)
    #body
  ]
}
#let dossier(body) = {
  block(width: 100%, breakable: false, inset: (x: 4mm, y: 3.5mm), above: 11pt, below: 12pt,
        fill: wash, stroke: (top: 1.05pt + ink, bottom: 0.65pt + ink))[
    #set par(leading: 5.5pt, spacing: 8.5pt, justify: true)
    #set text(size: 10.4pt, fill: soft)
    #body
  ]
}
#let item(mark, body, compact: false) = {
  let gap = if compact { 6pt } else { 10pt }
  block(width: 100%, above: gap, below: gap)[
    #set par(leading: 6.8pt, spacing: 9pt)
    #grid(columns: (6mm, 1fr), column-gutter: 1.3mm,
      text(font: din, fill: ruby, weight: 700, size: 10pt, mark), body)
  ]
}
#let diagram(path, num, title, sub) = {
  let compact = num == "01"
  block(width: 100%, breakable: false, above: if compact { 9pt } else { 13pt }, below: 13pt)[
    #set par(justify: false, leading: 3pt, spacing: 0pt)
    #block(width: 100%, stroke: (top: 1pt + ink), inset: (y: if compact { 1.7mm } else { 2.8mm }))[
      #pair([#micro("DIAGRAM " + num, size: 7pt, col: ruby) #h(1.8mm) #text(font: sans, weight: 600, size: 8.6pt, title)], micro(sub, face: mono, size: 6.5pt))
    ]
    #block(width: 100%, fill: ivory, inset: (x: 3mm, y: 2.4mm), stroke: (bottom: 0.45pt + rule))[
      #align(center, image(path, width: if compact { 130mm } else { 135mm }, alt: title))
    ]
  ]
}

#let bundle(primary, secondary) = {
  set par(leading: 4.2pt, spacing: 0pt, justify: false)
  block(below: 3.5pt)[#primary]
  text(fill: gray, size: 0.96em, secondary)
}

// The type size stays independent of the number of lines in a particular row.
#let records(cols, headers, rows, style: "") = {
  let wide = cols.len() >= 5
  let compact = style == "compact"
  let timeline = style == "timeline"
  let cast = style in ("dynasty", "cast")
  let size = if compact { 8.6pt } else if cast { 9.4pt } else if wide { 8.85pt } else { 9.4pt }
  let pad = if compact { 1.35mm } else if timeline or style == "cast" { 2.4mm } else { 1.85mm }
  block(width: 100%, breakable: style != "intact", above: 10pt, below: 13pt)[
    #set text(size: size, fill: ink, hyphenate: true)
    #set par(leading: if compact { 4pt } else if cast { 4.8pt } else if wide { 4.2pt } else { 4.5pt }, spacing: 4pt, justify: false)
    #table(
      columns: cols, align: left + top,
      stroke: (x, y) => (
        top: if y == 0 { 1.15pt + ink } else if y == 1 { 0.65pt + ink } else { 0.35pt + fine },
        bottom: if y == rows.len() { 0.95pt + ink }),
      fill: (_, y) => if y == 0 { ivory },
      inset: (x: if wide { 1.25mm } else { 1.55mm }, y: pad),
      table.header(repeat: true, ..headers.map(h => table.cell(breakable: false)[
        #set par(leading: 3.8pt)
        #text(font: sans, size: if wide { 7.6pt } else { 8.1pt }, weight: 600, h)
      ])),
      ..rows.flatten().map(it => table.cell(breakable: false, it)),
    )
  ]
}

#let lexicon(body) = {
  set par(leading: 4.2pt, spacing: 5pt, justify: false)
  columns(2, gutter: 7.8mm, body)
}
#let category(title) = {
  block(sticky: true, breakable: false, above: 8pt, below: 6pt, width: 100%,
      stroke: (top: 0.85pt + ink, bottom: 0.45pt + rule), inset: (y: 2mm))[
    #text(font: sans, size: 9pt, weight: "bold", fill: ruby, title)
  ]
}
#let term(n, en, zh, desc) = {
  if n == "78" { colbreak() }
  block(width: 100%, above: 4pt, below: 5pt, breakable: false, stroke: (bottom: 0.35pt + fine),
        inset: (bottom: 4.8pt))[
    #set par(leading: 4.4pt, spacing: 0pt)
    #set text(size: 9.25pt)
    #grid(columns: (6mm, 1fr), align: left + top, column-gutter: 1mm,
      text(font: din, size: 8.6pt, fill: ruby, n),
      [
        #text(font: sans, size: 8.9pt, weight: "bold", en)
        #h(0.9mm)
        #box(text(font: ("PingFang SC", "Helvetica Neue"), size: 8pt, lang: "zh", region: "CN", fill: gray, zh))
        #v(3.4pt)
        #desc
      ])
  ]
}

// Page references for readers looking up a character or group.
#let profile-index(entries) = {
  set par(justify: false, spacing: 0pt, leading: 4pt)
  block(width: 100%, above: 20pt, below: 4pt, inset: (bottom: 6pt), stroke: (bottom: 0.85pt + ink))[
    #pair(micro("IN THIS VOLUME", col: ruby), micro("PAGE"))
  ]
  for (num, section) in entries {
    let loc = label("sec-" + num)
    block(spacing: 0pt, width: 100%, inset: (y: 5pt), stroke: (bottom: 0.45pt + fine))[
      #context link(loc, grid(columns: (12mm, 1fr, auto), align: left + horizon,
        text(font: din, fill: ruby, size: 9.2pt, num),
        text(font: serif, size: 10.4pt, section),
        text(font: din, size: 9.4pt, str(counter(page).at(loc).first()))))
    ]
  }
}

#let directory-entry(anchor, name, desc) = {
  let target = label(anchor)
  set par(leading: 4.6pt, justify: false)
  block(width: 100%, above: 0pt, below: 0pt, breakable: false,
        inset: (y: 11.5pt), stroke: (bottom: 0.45pt + rule))[
    #context link(target, grid(
      columns: (23mm, 1fr, 8mm), align: (left + top, left + top, right + top),
      text(font: sans, weight: 600, size: 9pt, fill: ruby, name),
      text(size: 10.5pt, desc),
      text(font: din, size: 10pt, str(counter(page).at(target).first())),
    ))
  ]
}
