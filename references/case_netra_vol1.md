# Case study — Netra Tantra, Volume I

A complete run of the pipeline on the KSTS edition of the Netra Tantra with
Kṣemarāja’s Uddyota.

## Scope

- Work: Netra Tantra, 22 adhikāra in the complete text.
- Source: KSTS XLVI (1926), Volume I = adhikāras 1–15.
- Missing: adhikāras 16–22, KSTS LXI (1939), Volume II.
- Output: 353 A5 pages, 15 chapters, index, apparatus.

The scope audit caught the 15/22 gap before delivery; the cover and index now
say “Volume I” and point to Volume II.

## Numbers

| chapter | units | verses | OCR coverage | pages |
|---|---|---|---|---|
| I | 131 | 1–? (duplicate 9 documented) | — | 8–49 |
| II | 85 | — | — | 52–71 |
| III | 243 | 1–? | 89.6 % | 74–115 |
| IV | 39 | 1–? | 92.2 % | 118–127 |
| V | 34 | 1–10 | 91.7 % | 130–137 |
| VI | 96 | 1–50 | 94.7 % | 140–159 |
| VII | 90 | 1–53 | 95.0 % | 162–193 |
| VIII | 146 | 1–63 | 91.3 % | 196–231 |
| IX | 73 | 1–27 | 88.9 % | 234–247 |
| X | 83 | 1–45 | 91.3 % | 250–265 |
| XI | 75 | 1–33 | 88.3 % | 268–281 |
| XII | 44 | 1–15 | 93.2 % | 284–293 |
| XIII | 107 | 1–50 | 93.8 % | 296–313 |
| XIV | 29 | 1–11 | 90.3 % | 316–323 |
| XV | 67 | 1–29 | 91.2 % | 326–337 |

## What the pipeline caught

- VII: an unnumbered prefatory stanza had been merged with v. 1.
- IX: `śṛṇu sundari …` was not the first half of v. 4; it is an unnumbered
  quotation followed by a gloss.
- VIII: `anāsādādvac cha` is `anāsādād baddha`, “called bound”, not “called
  Śiva”.
- X: `vyāktam` is `vyāttam`; `pāraseśa` is `pārameśa`.
- XI: `rāmasrotas` is `vāmasrotas`, the left current.
- XIII: `mṛtyujijjñāma` is `mṛtyujidājñā`, the command of Mṛtyujit.
- XIV: `śiva` is an adjective, not the god; `adhikāra` is “chapter”.
- XV: `brahmaṇā` is the brahman-formula, not Brahmā.

## Cost

- Translation: parallel slices, 4–8 k characters each.
- Review: 19 Gemini 3.1 Pro chunks across the volume.
- Review spend: on the order of a few tenths of a dollar; the expensive part
  was verification time, not tokens.
- Fixed per-chapter overhead dominates short chapters; group them.

## Layout notes

- Italian drives page height; only `uddyota` is split.
- A5 budget 495 pt for dense commentary; 520 pt would overflow.
- One spread overflowed before the limit was reduced: Italian ran onto a page
  headed “IAST” and left a blank verso. `check_pdf.py` now catches this.
- Index uses 3–4-line descriptions, five chapters per page, page numbers
  verified in a second pass.
