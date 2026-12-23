// English edition. Page breaks between public functions and counter resets
// belong to the book compiler. Every dimension here is local to a single leaf.
#let paper = rgb("#FCFAF5")
#let ivory = rgb("#F6F4EE")
#let sand = rgb("#F4F1EA")
#let night = rgb("#0B0D12")
#let charcoal = rgb("#0D1017")
#let ink = rgb("#1C1917")
#let grey = rgb("#3F3B37")
#let muted = rgb("#645F58")
#let rule = rgb("#C9C3B8")
#let red = rgb("#A61C3C")
#let signal = rgb("#FCEE0A")
#let light = rgb("#D6D3D1")
#let silver = rgb("#A8A29E")
#let steel = rgb("#E7E5E4")
#let sans = ("Helvetica Neue", "Helvetica", "Arial")
#let roman = "Libertinus Serif"
#let mono = ("PT Mono", "Menlo", "DejaVu Sans Mono")
#let condensed = ("DIN", "DIN Alternate", "Helvetica Neue")
#let number = ("DIN Alternate", "DIN", "Helvetica Neue")
#let repo = "github.com/windsor8890/cyberpunk-2077-chronicles"
#let url = "https://" + repo
#let name = "Chronicles of Cyberpunk 2077"
#let margins = (top: 22mm, bottom: 21mm, left: 22mm, right: 22mm)

#let code-line(body, size: 6.5pt, color: muted, spacing: 0.10em) = {
  text(font: mono, size: size, tracking: spacing, fill: color, body)
}
#let pair(a, b, vertical: horizon) = grid(
  columns: (1fr, auto), align: (left + vertical, right + vertical), a, b,
)
#let barcode(color, height) = {
  let bars = (1.4, 0.6, 2.0, 0.7, 0.7, 1.6, 0.5, 2.1, 0.8, 1.2, 0.6,
    0.6, 1.8, 0.7, 1.3, 0.6, 2.2, 0.9, 0.5, 1.5, 0.7, 1.1)
  stack(dir: ltr, spacing: 1.05pt,
    ..bars.map(w => rect(width: w * 1pt, height: height, fill: color, stroke: none)),
  )
}

// The cover follows the original 104 / 4.5 / 151.5 mm split.
#let cover(img-path) = {
  set page(width: 185mm, height: 260mm, margin: 0mm, fill: ivory, header: none, footer: none, numbering: none)
  set par(first-line-indent: 0pt, spacing: 0pt, leading: 4pt, justify: false)
  set text(font: roman, fill: ink, hyphenate: false)
  stack(
    dir: ttb, spacing: 0pt,
    block(width: 185mm, height: 104mm, inset: (top: 12mm, x: 13mm, bottom: 8mm))[
      #block(width: 100%, stroke: (bottom: 1.2pt + ink), inset: (bottom: 3mm))[
        #pair(
          [
            #box(width: 3mm, height: 3mm, fill: red, baseline: 0.4pt)
            #h(2mm)
            #code-line(size: 6.6pt, color: grey, spacing: 0.14em)[NIGHT CITY \/\/ ARCHIVAL EDITION]
          ],
          code-line(size: 6.6pt, spacing: 0.13em)[DEC 2026 · v1.0],
        )
      ]
      #v(10mm)
      #grid(
        columns: (1fr, 44mm),
        [
          #block(width: 100%, height: 66.5mm, inset: (right: 6mm), stroke: (right: 0.6pt + rule))[
            #text(font: number, size: 8.2pt, weight: 700, tracking: 0.19em, fill: red)[AN ILLUSTRATED HISTORY OF NIGHT CITY]
            #v(10mm)
            #stack(
              dir: ttb, spacing: 3.5mm,
              text(size: 42pt, weight: 700, tracking: -0.015em)[Chronicles of],
              [
                #text(size: 42pt, weight: 700, tracking: -0.015em)[Cyberpunk]
                #h(1mm)
                #box(stroke: (bottom: 3pt + signal), inset: (bottom: 1.2pt))[
                  #text(font: condensed, size: 44pt, weight: 700)[2077]
                ]
              ],
            )
            #v(10mm)
            #set par(leading: 6.5pt)
            #text(size: 11.5pt, fill: grey)[From the Collapse to the twilight of the Blackwall]
            #linebreak()
            #text(size: 9.5pt, fill: muted)[Including the events of 2078 and the 2079 epilogue to #text(style: "italic")[The Tower]]
          ]
        ],
        [
          #block(width: 100%, height: 66.5mm, inset: (left: 6.5mm))[
            #stack(dir: ttb, spacing: 1.5mm,
              text(font: condensed, size: 28pt, weight: 700)[1980s],
              [
                #box(width: 7.5mm, height: 1.7pt, fill: red, baseline: -9pt)
                #text(font: condensed, size: 28pt, weight: 700)[2077]
              ],
            )
            #v(7mm)
            #set par(leading: 4.8pt)
            #code-line(size: 6.6pt, spacing: 0.055em)[
              60 ILLUSTRATIONS #linebreak()
              57 TABLES #linebreak()
              18 DIAGRAMS
            ]
            #v(1fr)
            #block(width: 100%, stroke: (top: 0.6pt + rule), inset: (top: 3.5mm))[
              #set text(font: sans, size: 7.4pt, fill: grey)
              #grid(
                columns: (5.5mm, 1fr), row-gutter: 2mm,
                ..(("I", "Chronicles"), ("II", "Treatises of 2077"), ("III", "Biographies"), ("A", "Transmedia Archives")).map(
                  p => (text(font: number, weight: 700, fill: red, p.first()), p.last()),
                ).flatten()
              )
            ]
          ]
        ],
      )
    ],
    rect(width: 185mm, height: 1.2mm, fill: signal, stroke: none),
    rect(width: 185mm, height: 3.3mm, fill: night, stroke: none),
    block(width: 185mm, height: 151.5mm)[
      #image(img-path, width: 185mm, height: 151.5mm, fit: "cover",
        alt: "An NCART train crosses a palm-lined boulevard beneath holographic koi at sunset.")
      #place(bottom + left)[
        #rect(width: 185mm, height: 21mm, stroke: none,
          fill: gradient.linear(rgb(11, 13, 18, 0), rgb(11, 13, 18, 235), angle: 90deg))
      ]
      #place(bottom + left)[
        #block(width: 185mm, inset: (x: 13mm, bottom: 5.5mm))[
          #pair(
            [
              #text(font: sans, weight: 600, tracking: 0.12em, size: 7.4pt, fill: white)[ENGLISH EDITION]
              #h(2mm)
              #text(font: number, weight: 700, fill: signal, size: 8pt)[v1.0]
            ],
            code-line(size: 6pt, spacing: 0.13em, color: steel)[UNOFFICIAL FAN CHRONICLE · NONCOMMERCIAL],
          )
        ]
      ]
    ],
  )
}

#let half-title() = {
  v(54mm)
  align(center)[
    #box(width: 14mm, stroke: (bottom: 0.5pt + rule), baseline: -2.5pt)
    #h(3mm)
    #code-line(size: 7pt, spacing: 0.2em)[NC \/\/ 2077]
    #h(3mm)
    #box(width: 14mm, stroke: (bottom: 0.5pt + rule), baseline: -2.5pt)

    #v(15mm)
    #text(size: 24pt, weight: 700)[#name]
    #v(7mm)
    #text(font: number, size: 9pt, tracking: 0.20em, fill: muted)[NIGHT CITY · 1980s–2077]
    #v(13mm)
    #rect(width: 16mm, height: 2pt, fill: signal, stroke: (bottom: 0.6pt + ink))
    #v(12mm)
    #box(width: 112mm)[
      #set par(leading: 6.4pt)
      #text(size: 11.2pt, style: "italic", fill: grey)[
        A history of Night City in nine volumes #linebreak()
        with a guide to the sources and a bilingual glossary
      ]
    ]
    #v(15mm)
    #text(font: sans, size: 7.5pt, tracking: 0.14em)[ILLUSTRATED EDITION]
    #h(2mm) #text(fill: red)[·] #h(2mm)
    #text(font: number, size: 8pt, weight: 700)[v1.0]
    #h(2mm) #text(fill: red)[·] #h(2mm)
    #text(font: sans, size: 7.5pt, tracking: 0.12em)[DECEMBER 2026]
  ]
}

#let colophon() = {
  v(14mm)
  [
    #box(width: 6mm, height: 1.4pt, fill: red, baseline: -2.2pt)
    #h(2.5mm)
    #code-line(spacing: 0.18em)[ARCHIVAL EDITION · COLOPHON]
  ]
  v(1fr)
  text(size: 17pt, weight: 700, name)
  v(3.5mm)
  text(font: number, size: 8pt, tracking: 0.17em, fill: muted)[AN ILLUSTRATED HISTORY OF NIGHT CITY]
  v(7mm)
  let row(key, data) = (
    text(font: sans, size: 8pt, weight: 600, fill: muted, key),
    text(size: 9.6pt, fill: grey, data),
  )
  block(width: 100%, stroke: (top: 1.2pt + ink, bottom: 1.2pt + ink), inset: (y: 5mm))[
    #set par(leading: 5.4pt)
    #grid(
      columns: (29mm, 1fr), row-gutter: 3mm, column-gutter: 3mm,
      ..row("Edition", [English illustrated edition, v1.0 · December 2026]),
      ..row("Format", [185 × 260 mm, set in 11 pt Libertinus Serif with a 141 mm text column.]),
      ..row("Contents", [Nine volumes and an appendix. The book contains 60 illustrations, 57 tables, 18 diagrams, and an 84-entry bilingual glossary.]),
      ..row("Sources", [The sources include #emph[Cyberpunk RED], #emph[Cyberpunk 2077] through Patch 2.51, #emph[Phantom Liberty], both #emph[Edgerunners] series, the novel #emph[No Coincidence], and the Dark Horse comics. Appendix A.6 lists the works consulted through December 2026.]),
      ..row("Illustrations", [The editor reviewed all AI-assisted images against the game and its published guides. The illustrations are unofficial fan art.]),
      ..row("Rights", [The project distributes the text, art, and PDF under CC BY-NC-ND 4.0 and the scripts under the MIT License. Please share the book intact with the credits and notices in place.]),
      ..row("Fan work", [This independent, noncommercial work has no affiliation with or endorsement from CD PROJEKT RED or R. Talsorian Games. The characters, setting, and trademarks belong to their respective owners. Do not sell copies or charge for access.]),
    )
  ]
  v(6mm)
  pair(
    barcode(ink, 7mm),
    align(right)[
      #set par(leading: 4.4pt)
      #code-line(size: 6.3pt, spacing: 0.10em)[NC-2077-EN-V10]
      #linebreak()
      #link(url)[#code-line(size: 6.6pt, spacing: 0.035em)[#repo]]
    ],
    vertical: bottom,
  )
}

#let vol-ref(n) = label("vol-" + (if n < 10 { "0" } else { "" }) + str(n))

#let note() = {
  let head = block(width: 100%, stroke: (bottom: 0.45pt + rule), inset: (bottom: 1.8mm))[
    #set text(font: sans, size: 7.3pt, weight: "medium", tracking: 0.11em, fill: muted)
    #pair(upper(name), [READING GUIDE], vertical: bottom)
  ]
  set page(header: head, header-ascent: 6mm, footer-descent: 6mm,
    footer: context align(center)[#text(font: number, size: 9pt, fill: black)[#counter(page).display("i")]])
  v(8mm)
  block(width: 100%, stroke: (bottom: 1.2pt + ink), inset: (bottom: 3mm))[
    #pair(text(size: 19pt, weight: 700)[How to Read This Book],
          code-line(spacing: 0.15em)[EDITORIAL NOTE], vertical: bottom)
  ]
  v(10mm)
  let item(topic, desc) = block(width: 100%, below: 5mm)[
    #grid(
      columns: (27mm, 1fr), column-gutter: 3mm,
      text(font: sans, size: 8.6pt, weight: 600, fill: red, topic),
      {
        set par(leading: 6.8pt)
        text(size: 11pt, desc)
      },
    )
  ]
  item("Structure")[This book borrows a form from traditional Chinese histories. The chronicles follow events in time, the treatises examine a society from several angles, and the biographies tell the stories of the people who shaped it.]
  item("Dates")[The main account ends in 2077. The second #emph[Edgerunners] story takes place in 2078. Only the ending called #emph[The Tower] takes V to 2079. Appendix A lists publication dates separately from the years in which the stories unfold.]
  item("Evidence")[What a character remembers can differ from what another source records. For an example, compare Johnny Silverhand’s memories of the 2023 Arasaka Tower bombing with the tabletop accounts in §1.4.]
  item("Names")[Look up English names and their Simplified Chinese equivalents in the glossary in Appendix A.5. For the changing meanings of Night City slang, see §8.6.]
  v(3mm)
  block(width: 100%, fill: sand, stroke: (top: 1pt + ink, bottom: 0.6pt + rule), inset: (x: 5mm, y: 5mm))[
    #text(font: sans, size: 8pt, weight: 600, tracking: 0.12em)[NOTES ON THE EVIDENCE]
    #v(4mm)
    #set par(leading: 5.5pt)
    #set text(size: 9.8pt, fill: grey)
    #grid(
      columns: (25mm, 1fr), row-gutter: 3.1mm,
      text(font: number, size: 8pt, tracking: 0.07em, fill: red)[CANON],
      [The published works, game dialogue, or official announcements support the account.],
      text(font: number, size: 8pt, tracking: 0.07em, fill: rgb("#854D0E"))[THEORY],
      [Players have proposed an explanation for the clues they found.],
      text(font: number, size: 8pt, tracking: 0.07em, fill: muted)[OPEN],
      [The sources leave a question unanswered or a detail unverified.],
    )
  ]
  v(9mm)
  block(width: 100%, stroke: (bottom: 0.5pt + rule), inset: (bottom: 2.4mm))[
    #text(font: sans, size: 8.0pt, weight: 600, tracking: 0.14em, fill: muted)[WHERE TO BEGIN]
  ]
  v(4mm)
  grid(
    columns: (30mm, 1fr), row-gutter: 2.75mm,
    ..(("Part I", 1, "Chronicles", "The rise of Night City and the choices V faces"),
       ("Part II", 3, "Treatises of 2077", "Power, technology, and daily life"),
       ("Part III", 9, "Biographies", "The people behind the events"),
       ("Appendix A", 10, "Transmedia Archives", "Sources and the bilingual glossary")).map(
      data => (
        text(font: sans, size: 8.5pt, weight: 600, fill: red, data.at(0)),
        link(vol-ref(data.at(1)))[#text(size: 9.6pt, fill: ink)[#data.at(2) #h(1mm) — #h(1mm) #data.at(3)]],
      ),
    ).flatten()
  )
  v(7mm)
  text(size: 9.5pt, style: "italic", fill: muted)[Spoilers throughout. The text covers the major game endings and both anime series.]
}

#let prelims() = {
  set page(width: 185mm, height: 260mm, margin: margins, fill: paper, header: none, footer: none)
  set par(first-line-indent: 0pt, leading: 5pt, spacing: 0pt, justify: false)
  set text(font: roman, size: 11pt, fill: ink, hyphenate: false)
  half-title()
  pagebreak()
  colophon()
  pagebreak()
  note()
}

// Each divider uses the same left edge and watermark as its Chinese counterpart.
#let parts = (
  (
    "I", "PART I", "Chronicles", "1980s–2077",
    "The future didn’t rot overnight. For a century, we let one merger after another go through, signed bill after bill into law, and put a price on every soul. By the time we noticed, the ruins were glowing neon.",
    (
      (1, "A Century of Upheaval (1980s–2077)", "The Collapse, the Corporate Wars, the bombing of Arasaka Tower, and the rebuilding of Night City."),
      (2, "Twilight of the Blackwall", "V’s story, the choices in Phantom Liberty, the tarot endings, and five unresolved mysteries."),
    ),
  ),
  (
    "II", "PART II", "Treatises of 2077", "NIGHT CITY AND THE WORLD",
    "From an orbital casino, the city is a pinprick of light. From a ripperdoc’s chair, you can see what it costs to live there.",
    (
      (3, "Power on Earth and in Orbit (2077)", "The NUSA, the Free States, the Highriders, and the trade routes to the Moon."),
      (4, "Night City and the Badlands", "The six districts, the walls of Dogtown, and the roads beyond the city limits."),
      (5, "Megacorporations and Public Power", "Arasaka, Militech, and the companies that patrol the streets and answer emergency calls."),
      (6, "Gangs, Nomads, and the Underworld", "The gangs of Night City, the Seven Nomad Nations, and the mercs at the Afterlife."),
      (7, "Cyberware and the Net", "Implants, cyberpsychosis, the Old Net, and the minds inside Mikoshi."),
      (8, "Life and Culture in Night City", "Work and wages, food, fashion, radio stations, faith, and street slang."),
    ),
  ),
  (
    "III", "PART III", "Biographies", "1919–2079",
    "Neon and concrete give Night City its bones. What feeds its appetite? Blood feuds behind boardroom glass, ghosts stirring in the Old Net, and a thousand dreams burning down to ash on the street.",
    (
      (9, "People and Factions of Night City", "The Arasaka family, the legends of the 2020s, V’s friends and enemies, and two generations of edgerunners."),
    ),
  ),
  (
    "A", "APPENDIX A", "Transmedia Archives", "1988–2026",
    "The city has lived a hundred years in the space of four decades. It began with dice, paper, and a group of people around a table.",
    (
      (10, "Books, Games, Anime, and Bilingual Glossary", "A publication history, the game’s major updates, disputed accounts, and 84 English terms with their Simplified Chinese equivalents."),
    ),
  ),
)

#let divider(index) = {
  let (mark, part, title, period, quote, volumes) = parts.at(index - 1)
  let extent = if index == 4 {"REFERENCE"} else if index == 3 {"VOLUME IX"} else if index == 2 {"VOLUMES III–VIII"} else {"VOLUMES I–II"}
  set page(width: 185mm, height: 260mm, margin: 0mm, fill: charcoal, header: none, footer: none)
  set par(first-line-indent: 0pt, spacing: 0pt, leading: 5pt, justify: false)
  set text(font: roman, hyphenate: false, fill: white)
  place(top + right, dx: -14mm, dy: 30mm)[
    #text(font: ("Georgia", roman), size: 280pt, weight: 700, fill: rgb(252, 238, 10, 18))[#mark]
  ]
  block(width: 185mm, height: 260mm, inset: margins)[
    #block(width: 100%, stroke: (bottom: 0.5pt + rgb(214, 211, 209, 60)), inset: (bottom: 3mm))[
      #pair(code-line(upper(name), color: silver, spacing: 0.13em), code-line(extent, color: silver, spacing: 0.13em))
    ]
    #v(57mm)
    #box(width: 9mm, height: 2pt, fill: signal, baseline: -2.2pt)
    #h(3mm)
    #code-line(size: 8pt, spacing: 0.20em, color: signal)[#part]
    #v(9.5mm)
    #text(size: 33pt, weight: 700)[#title]
    #v(8mm)
    #text(font: condensed, size: 18pt, weight: 700, tracking: 0.06em, fill: light)[#period]
    #v(14mm)
    #box(width: 118mm, stroke: (left: 1.8pt + rgb("#E11D48")), inset: (left: 4.5mm, y: 1mm))[
      #set par(leading: 6.5pt)
      #text(size: 11.5pt, style: "italic", fill: steel)[#quote]
    ]
    #v(1fr)
    #block(width: 100%, stroke: (top: 0.6pt + rgb(252, 238, 10, 120)), inset: (top: 5mm))[
      #grid(
        columns: if volumes.len() == 1 { (105mm,) } else { (1fr, 1fr) },
        column-gutter: 8mm, row-gutter: 7mm,
        ..volumes.map(volume => {
          let (id, label-text, desc) = volume
          let caption = if id == 10 { "APPENDIX A" } else { "VOLUME " + numbering("I", id) }
          link(vol-ref(id), block(width: 100%)[
            #text(font: number, size: 8.4pt, weight: 700, tracking: 0.10em, fill: signal)[#caption]
            #v(3.4mm)
            #text(size: 10.6pt, weight: 700, fill: white)[#label-text]
            #v(3.4mm)
            #set par(leading: 4pt)
            #text(font: sans, size: 7.9pt, fill: light)[#desc]
          ])
        })
      )
    ]
  ]
}

#let back(qr-path) = {
  set page(width: 185mm, height: 260mm, margin: 0mm, fill: night, header: none, footer: none, numbering: none)
  set par(first-line-indent: 0pt, spacing: 0pt, leading: 4.5pt, justify: false)
  set text(font: roman, fill: white, hyphenate: false)
  stack(
    dir: ttb, spacing: 0pt,
    rect(width: 185mm, height: 2mm, fill: signal, stroke: none),
    block(width: 185mm, height: 258mm, inset: (top: 24mm, bottom: 21mm, x: 22mm))[
      #pair(
        code-line(upper(name), spacing: 0.13em, color: silver),
        code-line(spacing: 0.13em, color: signal)[EDITION 2026.12 · v1.0],
      )
      #v(50mm)
      #box(width: 124mm, stroke: (left: 2pt + rgb("#E11D48")), inset: (left: 5mm, y: 1.5mm))[
        #text(size: 14pt, style: "italic")[“High tech, low life. Style over substance.”]
      ]
      #v(13mm)
      #box(width: 126mm)[
        #set par(leading: 6.8pt)
        #text(size: 11pt, fill: light)[
          Richard Night wanted to build a city free of crime. By 2077, a vending machine on the corner will sell you a pistol for a hundred eddies.
        ]
        #v(4mm)
        #text(size: 11pt, fill: light)[
          How did his city get here? Follow its history through four Corporate Wars, the bombing of Arasaka Tower, and the years under a red sky. Then walk its streets with the people who rebuilt it, the people who own it, and the ones still trying to make a name for themselves.
        ]
      ]
      #v(10mm)
      #text(font: sans, size: 7.5pt, tracking: 0.10em, fill: silver)[9 VOLUMES  ·  1 APPENDIX  ·  60 ILLUSTRATIONS  ·  57 TABLES  ·  18 DIAGRAMS]
      #v(1fr)
      #block(width: 100%, stroke: (top: 0.6pt + rgb(214, 211, 209, 80)), inset: (top: 6mm))[
        #grid(
          columns: (28mm, 1fr), column-gutter: 6mm, align: left + horizon,
          link(url, box(fill: paper, inset: 2mm, radius: 1pt)[
            #image(qr-path, width: 24mm, height: 24mm, alt: "QR code for the project on GitHub")
          ]),
          [
            #text(font: sans, size: 8.4pt, weight: 600, tracking: 0.06em, fill: white)[Scan to visit the project on GitHub]
            #v(3mm)
            #link(url)[#code-line(size: 7.2pt, spacing: 0.025em, color: signal)[#repo]]
            #v(3.2mm)
            #set par(leading: 4.4pt)
            #text(size: 8.2pt, fill: silver)[
              An unofficial, noncommercial fan work, independent of CD PROJEKT RED and R. Talsorian Games. The illustrations were made with AI assistance and reviewed by hand. The book and art are shared under CC BY-NC-ND 4.0, the scripts under MIT.
            ]
          ],
        )
      ]
      #v(7mm)
      #pair(
        barcode(steel, 5.5mm),
        code-line(size: 6pt, spacing: 0.12em, color: silver)[NC-2077-EN-V10 · FREE TO READ · DO NOT RESELL],
        vertical: bottom,
      )
    ],
  )
}
