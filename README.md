# Tantric & Indic Bilingual Edition — OpenCode Skill

A reusable pipeline for scholarly facing-page editions of Sanskrit, Tantric
and Indic texts: source audit, chapter-by-chapter translation, scan
verification, cross-vendor review, apparatus and index, compiled to PDF with
Typst.

## What it does

- **Source audit first.** Inventories chapters, verses, colophons, page offset
  and — critically — the edition’s total chapter count and volume split.
- **OCR from a scan.** Bundled DharmaMitra wrapper (`mitra_ocr.py`) with
  chunking, resume/range, transliteration and page-marked output, plus a
  chapter splitter.
- **Chapter as the unit of work.** Normalized JSON per chapter, with `mula`,
  `mangala`, `uddyota`, `rubric` and `variant` units.
- **Cost profiles.** `economy`, `standard` and `thorough`; cheap translation
  with a strong reviewer by default; risk-based review; a cost ledger.
- **Scan verification.** Split verses, early or duplicated numbers, unnumbered
  stanzas and lacunae are checked against the printed page before review.
- **Verified review.** Gemini Pro proposals are checked against the print;
  applied and rejected proposals are logged.
- **Apparatus.** Per-chapter OCR → edition corrections, conjectures marked,
  unresolved readings listed.
- **Volume assembly.** Italian-driven facing-page packing, chapter title
  pages, index with 3–4-line descriptions, explicit volume scope.
- **Typographic QA.** Overflow, parity, blank pages, mixed-language pages,
  page map and index references.

## Directory

```
tantric-bilingual-book/
├── SKILL.md
├── README.md
├── scripts/
│   ├── audit_source.py          # chapter/verse/scope inventory
│   ├── build_chapter.py         # partN.py → chapter JSON
│   ├── qa_chapter.py            # sequence, coverage, glossary
│   ├── pack_spreads.py          # facing-page packing
│   ├── check_pdf.py             # overflow/parity/page map
│   ├── make_review_chunks.py    # review prompt files
│   ├── cost_ledger.py           # actual usage and recalibration
│   ├── estimate_cost.py         # pre-flight estimate
│   ├── clean_ocr.py             # OCR helper
│   ├── mitra_ocr.py             # DharmaMitra OCR wrapper
│   ├── split_ocr_chapters.py    # page-marked OCR → chapter files
│   ├── requirements-ocr.txt     # pypdf + requests for OCR
│   └── smart_router.py          # optional cost router
├── templates/
│   ├── template_combined_a5.typ # data-driven facing-page template
│   ├── edition.example.json     # manifest template
│   └── bilingual_spread.typ     # minimal starter
└── references/
    ├── pipeline_checklist.md
    ├── translation_brief.md
    ├── review_prompt_it.md
    ├── review_prompt_en.md
    ├── apparatus_and_index.md
    ├── cost_profiles.md
    ├── dharmamitra_ocr.md
    ├── case_netra_vol1.md
    ├── trika_kashmir_glossary.md
    └── indic_vernacular_tantra.md
```

## Quick start

```bash
# 0. if you only have a scan, OCR it first
python3 -m venv .venv-ocr
.venv-ocr/bin/pip install -r scripts/requirements-ocr.txt
.venv-ocr/bin/python scripts/mitra_ocr.py scan.pdf -o work/scan-ocr.txt --devanagari
python3 scripts/split_ocr_chapters.py --input work/scan-ocr.txt \
  --out-dir work/chapters --pages "1:18-55,2:56-77"

# 1. describe the edition
cp templates/edition.example.json edition.json
python3 scripts/audit_source.py --manifest edition.json

# 2. estimate
python3 scripts/estimate_cost.py edition.json --profile standard

# 3. translate slices into work/chN/partM.py, then
python3 scripts/build_chapter.py --chapter 1 --parts work/ch1/part*.py \
  --out data/chapter1_combined.json --title-it "Capitolo I"
python3 scripts/qa_chapter.py data/chapter1_combined.json \
  --ocr work/chapters/ch01.txt

# 4. review
python3 scripts/make_review_chunks.py data/chapter1_combined.json \
  --prompt references/review_prompt_it.md --out-dir work/review

# 5. assemble
python3 scripts/pack_spreads.py --manifest edition.json \
  --out work/a5/combined_spreads.json
cp templates/template_combined_a5.typ work/a5/
(cd work/a5 && typst compile template_combined_a5.typ ../../output/book.pdf)

# 6. QA
python3 scripts/check_pdf.py output/book.pdf --manifest edition.json
```

## Cost policy

| profile | translation | review |
|---|---|---|
| economy | cheapest capable | risk-flagged + sample |
| standard | cheap routine, strong commentary | every chapter |
| thorough | strong commentary | everything + spot-check |

Character caps are soft. Slices are cut at unit boundaries, with a context
card, and a chapter-level consistency pass protects terminology across
slices. See `references/cost_profiles.md`.

## Installation

```bash
ln -s /path/to/tantric-bilingual-edition ~/.config/opencode/skills/tantric-bilingual-book
```

The Netra Tantra Volume I run is documented in
`references/case_netra_vol1.md`.
