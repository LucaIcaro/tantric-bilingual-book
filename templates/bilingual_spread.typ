// Typst Template for Scholarly Indic Bilingual Editions
// Supports A4 (Study/Draft) and A5/B5 (Book/Print) formats.
//
// Variables passed via JSON file (spreads.json) containing:
// { "paper": "a4" | "a5", "spreads": [ ... ] }

#let data = json("chapter_spreads.json")
#let paper-size = if "paper" in data { data.paper } else { "a4" }

#let is-a5 = (paper-size == "a5")
#let page-margins = if is-a5 {
  (top: 1.8cm, bottom: 1.8cm, inside: 2.2cm, outside: 1.6cm)
} else {
  (top: 2.2cm, bottom: 2.2cm, inside: 2.5cm, outside: 2.0cm)
}

#let body-size = if is-a5 { 9pt } else { 10.5pt }
#let verse-size = if is-a5 { 10pt } else { 11.5pt }

#set page(
  paper: paper-size,
  margin: page-margins,
  header: context {
    let p = counter(page).get().first()
    if p > 1 [
      #set text(size: if is-a5 { 7.5pt } else { 8.5pt }, fill: rgb("#555555"), font: "FreeSerif")
      #if calc.odd(p) [
        // Recto = Target Translation
        #h(1fr)
        _Traduzione italiana annotata_
        #h(1fr)
        #text(weight: "bold")[#p]
      ] else [
        // Verso = Source Indic Text
        #text(weight: "bold")[#p]
        #h(1fr)
        _Testo originale (IAST / Indic)_
        #h(1fr)
      ]
    ]
  },
  footer: none,
)

#set text(font: "FreeSerif", size: body-size, lang: "it")
#set par(justify: true, leading: if is-a5 { 0.58em } else { 0.62em })

#let render-unit-source(u) = {
  let isverse = (u.type == "mula" or u.type == "mangala" or u.type == "doha" or u.type == "pada")
  let text-content = if "sanskrit" in u { u.sanskrit } else if "indic" in u { u.indic } else { u.source }
  
  if isverse [
    #v(0.4em)
    #block(
      fill: rgb("#faf8f5"),
      stroke: (left: 2.5pt + rgb("#8b1e0f")),
      inset: (left: 0.7em, top: 0.35em, bottom: 0.35em, right: 0.5em),
      radius: (right: 2pt),
      width: 100%,
    )[
      #text(weight: "bold", size: verse-size)[#text-content]
    ]
    #v(0.25em)
  ] else [
    #block(width: 100%)[
      #text(size: body-size - 0.5pt)[#text-content]
    ]
    #v(0.3em)
  ]
}

#let render-unit-target(u) = {
  let isverse = (u.type == "mula" or u.type == "mangala" or u.type == "doha" or u.type == "pada")
  let text-content = if "italian" in u { u.italian } else if "translation" in u { u.translation } else { u.target }
  
  if isverse [
    #v(0.4em)
    #block(
      fill: rgb("#f6f8fa"),
      stroke: (left: 2.5pt + rgb("#1a4d7c")),
      inset: (left: 0.7em, top: 0.35em, bottom: 0.35em, right: 0.5em),
      radius: (right: 2pt),
      width: 100%,
    )[
      #text(weight: "bold", size: verse-size)[#text-content]
    ]
    #v(0.25em)
  ] else [
    #block(width: 100%)[
      #text(size: body-size - 0.5pt)[#text-content]
    ]
    #v(0.3em)
  ]
}

// ---------- Frontespizio (Pagina 1, Recto) ----------
#align(center)[
  #v(if is-a5 { 2.2cm } else { 3.5cm })
  #text(size: if is-a5 { 22pt } else { 28pt }, weight: "bold", font: "FreeSerif")[*Edizione Bilingue a Fronte*]
  #v(0.4cm)
  #text(size: if is-a5 { 12pt } else { 14pt }, style: "italic")[Testo originale Indic e Traduzione Filologica]
  #v(if is-a5 { 1.0cm } else { 1.8cm })
  #line(length: 40%, stroke: 0.5pt + rgb("#888888"))
  #v(0.6cm)
  #text(size: if is-a5 { 9.5pt } else { 11pt }, fill: rgb("#333333"))[
    *Verso (pagine pari):* Testo originale in traslitterazione accademica (IAST)\
    *Recto (pagine dispari):* Traduzione e apparato esegetico\
  ]
]

// ---------- Pagine a Fronte (Spreads) ----------
#for sp in data.spreads [
  // Pagina sinistra (Verso / Pari) = Testo Indic
  #pagebreak(to: "even")
  #for u in sp.units [
    #render-unit-source(u)
  ]

  // Pagina destra (Recto / Dispari) = Traduzione
  #pagebreak(to: "odd")
  #for u in sp.units [
    #render-unit-target(u)
  ]
]
