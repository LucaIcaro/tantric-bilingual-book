# Translation brief (binding)

Read the project glossary before starting. The source is a printed edition;
the OCR is imperfect. Produce one Python file per slice with only `UNITS` and
`UNCERTAIN`.

```python
UNITS = [
    ("k7a-m1", "mangala", "sanskrit IAST", "italian"),
    ("k7a-u1", "uddyota", "prose", "translation"),
    ("k7a-1", "mula", "verse", "translation"),
]
UNCERTAIN = [
    ("k7a-1", "doubtful reading: ..."),
]
```

Allowed types: `mula` (root text), `uddyota`/`commentary` (prose and quoted
verses), `mangala` (opening and closing benedictions), `rubric` (chapter
rubric, normally `m0`), `variant` (transmitted variant).

## Rules

1. Translate everything, including etymologies, grammatical glosses and
   quotations. No summaries, no omissions.
2. Verses quoted inside the commentary stay **inside** the commentary unit;
   they are not separate `mula` units.
3. Mantras and bīja are not translated: keep them in IAST.
4. Verse numbers are unreliable. Reconstruct the sequence from metre and
   glosses; keep the printed number when legible; log every reconstruction in
   `UNCERTAIN`.
5. Segment: one verse = one `mula`; one commentary paragraph = one
   `uddyota`; short connectors (`tatra`, `katham ity āha`, `upasaṃhara`) are
   separate `uddyota` units.
6. Remove running heads and page numbers; do not translate them.
7. Do not invent. Translate corrupt text literally and log it.
8. Do not modify shared files. Do not create `build.py`.
9. The file must import cleanly: no control characters, no unescaped quotes,
   no duplicate ids.

## Context card

Every slice is accompanied by:

- chapter number, title and a 3–4 line summary;
- the last two units of the previous slice, marked “context only”;
- the glossary subset relevant to the slice;
- a running decisions log (e.g. `sādhya` masculine, `vimarśa` masculine,
  `netra` = Eye);
- names, epithets and pronoun antecedents introduced earlier.

## Style

Academic target language, controlled sentences, no syntactic calque. Break
long Sanskrit compounds in the target language while preserving the sense.
Technical terms stay in IAST at first occurrence with a short gloss.
