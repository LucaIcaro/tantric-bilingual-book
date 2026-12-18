// Generic facing-page bilingual edition (A5/A4 data-driven).
// Compile with:
//   typst compile template_combined_a5.typ out.pdf --input data=path/to/spreads.json
#let data = json(sys.inputs.at("data", default: "combined_spreads.json"))
#let book = data.book

#set page(
  paper: data.paper,
  margin: (inside: 19mm, outside: 16mm, top: 17mm, bottom: 17mm),
  header: context {
    let p = counter(page).get().first()
    set text(size: 7pt, fill: rgb("#666666"))
    if calc.even(p) {
      align(right)[#book.title · #data.source_label]
    } else {
      align(left)[#data.target_label]
    }
  },
  footer: context {
    let p = counter(page).get().first()
    set text(size: 7pt, fill: rgb("#666666"))
    if calc.even(p) { align(left)[#p] } else { align(right)[#p] }
  },
)
#set text(font: ("FreeSerif", "DejaVu Serif"), size: 9.2pt)
#set par(justify: true, leading: 0.62em)
#set heading(numbering: none)

#let is-verse(t) = t in ("mula", "mangala")

#let render-sa(u) = {
  if u.type == "rubric" {
    block(width: 100%)[
      #text(size: 8pt, style: "italic", fill: rgb("#8b1e0f"))[#u.sanskrit]
    ]
    v(0.35em)
  } else if is-verse(u.type) {
    block(
      width: 100%,
      fill: rgb("#f6f8fa"),
      stroke: (left: 1.8pt + rgb("#1a4d7c")),
      inset: (left: 0.55em, top: 0.30em, bottom: 0.30em, right: 0.3em),
      radius: (right: 1.5pt),
    )[#text(weight: "bold", size: 9.6pt)[#u.sanskrit]]
    v(0.30em)
  } else {
    text(size: 8.4pt)[#u.sanskrit]
    v(0.28em)
  }
}

#let render-it(u) = {
  if u.type == "rubric" {
    block(width: 100%)[
      #text(size: 8pt, style: "italic", fill: rgb("#8b1e0f"))[#u.italian]
    ]
    v(0.35em)
  } else if is-verse(u.type) {
    block(
      width: 100%,
      fill: rgb("#f6f8fa"),
      stroke: (left: 1.8pt + rgb("#1a4d7c")),
      inset: (left: 0.55em, top: 0.30em, bottom: 0.30em, right: 0.3em),
      radius: (right: 1.5pt),
    )[#text(weight: "bold", size: 9.6pt)[#u.italian]]
    v(0.30em)
  } else {
    text(size: 8.6pt)[#u.italian]
    v(0.30em)
  }
}

// ---------- Title page ----------
#page(header: none, footer: none)[
  #v(1.9cm)
  #align(center)[
    #text(size: 7.5pt, tracking: 0.12em, fill: rgb("#555555"))[#book.series]
    #v(0.55cm)
    #line(length: 32%, stroke: 0.6pt + rgb("#8b1e0f"))
    #v(0.65cm)
    #text(size: 25pt, weight: "bold")[#book.title]
    #v(0.35cm)
    #text(size: 10.5pt, style: "italic")[#book.subtitle]
    #v(1.0cm)
    #if book.volume != "" [
      #text(size: 15pt, weight: "bold")[#book.volume]
      #v(0.15cm)
    ]
    #text(size: 13pt, weight: "bold")[#book.chapters_label]
    #v(0.2cm)
    #text(size: 9pt, style: "italic")[#book.chapter_names]
    #v(1.0cm)
    #line(length: 18%, stroke: 0.5pt + rgb("#999999"))
    #v(0.5cm)
    #text(size: 9pt)[Testo a fronte · facing-page edition]
  ]
  #v(1fr)
  #align(center)[
    #text(size: 7pt, fill: rgb("#666666"))[#book.source_note]
  ]
  #v(0.35cm)
]

// ---------- Index ----------
#page(header: none, footer: none)[]

#for (i, page_rows) in data.index_pages.enumerate() [
  #page(header: none)[
    #v(if i == 0 { 1.0cm } else { 1.2cm })
    #if i == 0 [
      #align(center)[
        #text(size: 8pt, tracking: 0.16em, fill: rgb("#555555"))[SOMMARIO]
        #v(0.35cm)
        #text(size: 16pt, weight: "bold")[#book.index_title]
        #v(0.3cm)
        #line(length: 14%, stroke: 0.6pt + rgb("#8b1e0f"))
        #v(0.5cm)
        #text(size: 8.2pt, style: "italic", fill: rgb("#444444"))[#book.index_subtitle]
      ]
      #v(0.75cm)
    ] else [
      #align(right)[#text(size: 7pt, tracking: 0.12em, fill: rgb("#777777"))[#book.index_title]]
      #v(0.5cm)
    ]
    #set par(justify: false)
    #table(
      columns: (55pt, 1fr, 20pt),
      inset: (x: 0pt, y: 5.0pt),
      stroke: none,
      ..page_rows.map(r => (
        [#text(size: 9pt, weight: "bold")[#r.num] #v(0.05em) #text(size: 7pt, style: "italic", fill: rgb("#555555"))[#r.title_sa]],
        [#text(size: 7.8pt)[#r.desc]],
        [#align(right)[#text(size: 8pt)[#r.page]]],
      )).flatten(),
    )
  ]
]

// ---------- Chapters ----------
#for ch in data.chapters [
  #context {
    if calc.even(counter(page).get().first()) { pagebreak() }
  }
  #page(header: none, footer: none)[]
  #page(header: none)[
    #v(3.4cm)
    #align(center)[
      #line(length: 12%, stroke: 0.6pt + rgb("#8b1e0f"))
      #v(0.7cm)
      #text(size: 8pt, tracking: 0.16em, fill: rgb("#555555"))[#book.title]
      #v(1.1cm)
      #text(size: 17pt, weight: "bold")[#ch.title_it]
      #v(0.35cm)
      #text(size: 10.5pt, style: "italic")[#ch.title_sa]
      #v(0.5cm)
      #if ch.subtitle_it != "" [
        #text(size: 9pt, fill: rgb("#333333"))[#ch.subtitle_it]
      ]
      #v(0.8cm)
      #line(length: 12%, stroke: 0.6pt + rgb("#8b1e0f"))
    ]
  ]

  #for sp in ch.spreads [
    #pagebreak(to: "even")
    #for u in sp.units [#render-sa(u)]
    #pagebreak(to: "odd")
    #for u in sp.units [#render-it(u)]
  ]
]

// ---------- Colophon ----------
#page(header: none, footer: none)[
  #v(1fr)
  #align(center)[
    #text(size: 7.5pt, tracking: 0.08em, fill: rgb("#555555"))[COLOPHON]
    #v(0.5cm)
    #line(length: 8%, stroke: 0.5pt + rgb("#999999"))
    #v(0.5cm)
    #text(size: 8.5pt, fill: rgb("#333333"))[#book.colophon]
    #v(0.8cm)
    #text(size: 8pt, style: "italic", fill: rgb("#8b1e0f"))[#book.colophon_final]
  ]
  #v(1fr)
]

// ---------- Apparatus ----------
#if data.apparatus != none [
  #pagebreak()
  #set page(header: context {
    let p = counter(page).get().first()
    align(right, text(size: 7pt, fill: rgb("#666666"))[#p])
  })
  #align(center)[
    #text(size: 8pt, tracking: 0.14em, fill: rgb("#555555"))[APPARATO]
    #v(0.45cm)
    #text(size: 15pt, weight: "bold")[#book.apparatus_title]
    #v(0.3cm)
    #line(length: 14%, stroke: 0.6pt + rgb("#8b1e0f"))
  ]
  #v(0.55cm)
  #text(size: 8.2pt)[#book.apparatus_intro]

  #for (i, sec) in data.apparatus.enumerate() [
    #pagebreak()
    #text(size: 11pt, weight: "bold")[#sec.title]
    #v(0.15cm)
    #text(size: 8pt, style: "italic", fill: rgb("#555555"))[#sec.subtitle]
    #v(0.3cm)
    #table(
      columns: (1fr, 1fr, 3.2cm),
      inset: (x: 3pt, y: 2.6pt),
      align: (left, left, right),
      stroke: (x, y) => if y == 0 { (bottom: 0.55pt + rgb("#888888")) }
        else if y == auto { none } else { (bottom: 0.22pt + rgb("#dddddd")) },
      table.header([*OCR*], [*Edizione*], [*Luogo*]),
      ..sec.rows.map(r => (
        text(font: "FreeSerif", r.at(0)),
        text(font: "FreeSerif", r.at(1)),
        text(size: 7pt, fill: rgb("#666666"), r.at(2)),
      )).flatten(),
    )
  ]
  #v(0.7cm)
  #text(size: 8pt, style: "italic", fill: rgb("#444444"))[#book.apparatus_note]
]
