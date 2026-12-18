---
name: Tantric Bilingual Book
description: Produce scholarly facing-page bilingual editions (Typst PDF) of Sanskrit, Tantric and Indic texts. Chapter-by-chapter pipeline with source audit, cost profiles, scan verification, cross-vendor review, apparatus and index.
---

# Tantric Bilingual Book

A reusable pipeline for scholarly facing-page editions: source text on the
verso, translation on the recto, commentary included, corrections recorded,
and an index with chapter descriptions. The engine is text-agnostic; the
Netra Tantra Volume I is a worked example, not a requirement.

Core rules:

1. **The printed edition is the authority.** OCR is a witness, not a source.
2. **No invention.** Lacunae are translated as transmitted and logged.
3. **A chapter is atomic.** It is done only when sequence, coverage, review
   and apparatus are done.
4. **Scope is explicit.** Audit chapter count and volume boundaries before
   translating; never call an edition complete without checking.
5. **Corrections are either evident OCR fixes or marked conjectures.**
6. **Cost is controlled by risk, not by cutting quality blindly.**

---

## 0. Edition manifest

Every project has an `edition.json` at its root. Start from
`templates/edition.example.json`. Scripts read it; nothing text-specific
lives in the code.

```json
{
  "title": "Netra Tantra",
  "subtitle": "with Kṣemarāja's Uddyota",
  "edition": "KSTS XLVI",
  "scope": {"volume": "I", "chapters": [1, 15], "total_chapters": 22},
  "structure": {
    "chapter_word": "adhikāra",
    "commentary": "Uddyota",
    "unit_types": ["mangala", "mula", "uddyota", "rubric", "variant"]
  },
  "source": {
    "ocr_dir": "work/chapters",
    "chapter_glob": "ch*.txt",
    "scan": "source/scan.pdf",
    "page_offset": 18
  },
  "language": {
    "source": "sa-IAST",
    "target": "it",
    "glossary": "references/glossaries/trika_it.md"
  },
  "quality": {"profile": "standard", "review": "all_chapters"},
  "budget": {"cap": 5.00, "currency": "USD"},
  "layout": {
    "trim": "a5",
    "page_budget_pt": 495,
    "split_types": ["uddyota"],
    "verso_label": "IAST",
    "recto_label": "Traduzione italiana"
  },
  "chapters": [
    {"number": 1, "title_sa": "prathamaḥ paṭalaḥ", "title_it": "Capitolo I",
     "subtitle_it": "", "ocr": "work/chapters/ch01.txt"}
  ]
}
```

Validate it with:

```bash
python3 scripts/audit_source.py --manifest edition.json
```

The audit prints chapters, character counts, verse numbers, missing numbers,
colophons, and warns if the manifest scope does not match the source.

### OCR from a scan (DharmaMitra)

If you only have a scanned PDF, OCR it first with the bundled wrapper:

```bash
python3 -m venv .venv-ocr
.venv-ocr/bin/pip install -r scripts/requirements-ocr.txt
.venv-ocr/bin/python scripts/mitra_ocr.py scan.pdf -o work/scan-ocr.txt --devanagari
python3 scripts/split_ocr_chapters.py --input work/scan-ocr.txt \
  --out-dir work/chapters --pages "1:18-55,2:56-77"
```

It handles the API limits (max 20 pages per request, one job at a time),
supports `--range`, `--combine` and transliteration, and writes
`END_OF_PAGE_NNN` markers. See `references/dharmamitra_ocr.md`. The PDF is
uploaded to the remote DharmaMitra service.

---

## 1. Plan and batch

- Choose the **quality profile** (see `references/cost_profiles.md`):
  `economy`, `standard` (default), `thorough`.
- Batch by character count and theme, not fixed pairs. Short chapters are
  grouped; long commentary chapters stand alone.
- Estimate before each batch:

```bash
python3 scripts/estimate_cost.py edition.json --profile standard
```

- Record actual usage in `work/cost_ledger.json`:

```bash
python3 scripts/cost_ledger.py --add --phase translation --chapter 7 \
  --model deepseek-flash --input-tokens 8000 --output-tokens 12000
```

- A global cap is an emergency stop; per-batch confirmation is the normal
  control. If a batch would exceed the cap, stop and ask.

---

## 2. Slice and brief

Cut at **unit boundaries**, never mid-verse or mid-gloss:

- target 5–8 k characters per translation slice; allow up to ~10 k to reach a
  clean boundary;
- never split a single `mula` or commentary paragraph;
- one subagent per slice, writing only `work/chN/partM.py`;
- every slice gets a context card: chapter summary, the last two units of the
  previous slice (read-only), glossary subset, names and pronoun antecedents.

Use `references/translation_brief.md` as the binding brief. Each part file
contains only:

```python
UNITS = [
    ("k7a-m1", "mangala", "sanskrit IAST", "italian"),
    ("k7a-u1", "uddyota", "prose", "translation"),
]
UNCERTAIN = [
    ("k7a-1", "doubtful reading: ..."),
]
```

Mantras and bīja stay in IAST; verse numbers are reconstructed from the print
and every reconstruction is logged in `UNCERTAIN`.

---

## 3. Assemble and validate

```bash
python3 scripts/build_chapter.py --chapter 7 --parts work/ch7/part*.py \
  --out data/chapter7_combined.json \
  --title-sa "saptamo 'dhikāraḥ" --title-it "Capitolo VII" \
  --subtitle-it "sūkṣmadhyāna — La meditazione sottile" \
  --rubric "atha śrīnetratantre | ... | saptamo'dhikāraḥ"
```

The script imports the parts, checks ids, empty units, allowed types, inserts
the `m0` rubric, and writes the normalized chapter JSON.

Then:

```bash
python3 scripts/qa_chapter.py data/chapter7_combined.json \
  --ocr work/chapters/ch07.txt
```

Gates: no duplicate ids, no empty units, verse sequence complete, no unit
below 50 % OCR support without explanation, glossary consistent.

---

## 4. Verify against the scan

Before any paid review, check the printed pages:

- verse numbers printed early or duplicated;
- unnumbered stanzas at chapter openings and closures;
- verses split by their own gloss;
- running heads to remove;
- lacunae and obviously corrupt readings.

Structural corrections go into the chapter JSON and the apparatus; they are
not left to the reviewer to discover.

---

## 5. Cross-vendor review

Create chunks and run the reviewer:

```bash
python3 scripts/make_review_chunks.py data/chapter7_combined.json \
  --prompt references/review_prompt_it.md --out-dir work/review
```

- 12–18 k characters per chunk, one unit of overlap, a two-sentence summary of
  the previous chunk.
- Verify every proposal against the printed text before applying it.
- Keep an applied/rejected table with reasons in the QA report.
- Never silently accept an editorial conjecture.

Review is the expensive phase: use it after automated QA and scan checks, and
in `economy` profile restrict it to risk-flagged chapters plus a sample.

---

## 6. Apparatus

For each chapter, record OCR → edition corrections:

```
(OCR form, edition form, place)
```

Rules:

- only corrections actually introduced;
- conjectures marked as such;
- no normalization of mere word division or sandhi;
- a closing note lists unresolved readings;
- the apparatus is selective, not a critical apparatus.

`references/apparatus_and_index.md` gives the format used by the template.

---

## 7. Volume assembly

```bash
python3 scripts/pack_spreads.py --manifest edition.json \
  --out work/a5/combined_spreads.json
cp templates/template_combined_a5.typ work/a5/
cd work/a5 && typst compile template_combined_a5.typ ../../output/book.pdf
```

- Italian drives page height; only configured types (normally `uddyota`) are
  split; sparse spreads are merged.
- Chapter title pages, rubrics, running heads, colophon.
- Index of chapters with 3–4-line descriptions and **verified page numbers**
  (two-pass compile: placeholders, read actual pages, replace).
- Cover states volume and scope, e.g. “Volume I · Capitoli I–XV”; a note says
  what the other volumes contain.

---

## 8. Typographic QA and delivery

```bash
python3 scripts/check_pdf.py output/book.pdf --manifest edition.json
```

Checks: page count, bottom/right overflow, blank pages, verso/recto labels,
Italian-on-verso leaks, chapter page map.

Deliver:

- `output/<slug>_A5.pdf`
- `output/<slug>_A5_sources.tar.gz` (data, work dirs, briefs, review reports,
  QA report, template, manifest)
- upload with `rclone copy` if configured;
- move superseded outputs to `superseded/`; never leave a file named
  “complete” for a partial edition.

---

## Cost profiles

See `references/cost_profiles.md`. Summary:

| profile | translation | review |
|---|---|---|
| economy | cheapest capable | risk-flagged chapters + sample |
| standard | cheap routine, stronger commentary | every chapter, chunked |
| thorough | strong commentary | everything + independent spot-check |

Character caps are soft scheduling targets, not truncation. Clean boundaries,
context cards, and a chapter-level consistency pass preserve quality better
than enlarging slices.

---

## Files

```
edition.json
data/chapterNN_combined.json
work/chNN/partN.py
work/chNN/build.py
work/a5/combined_spreads.json
work/qa/QA_*.md
work/review/rev_*.txt
output/book_A5.pdf
output/book_A5_sources.tar.gz
```

Reference documents:

- `references/pipeline_checklist.md` — gates and definition of done.
- `references/translation_brief.md` — binding translator brief.
- `references/review_prompt_it.md`, `review_prompt_en.md` — review prompts.
- `references/apparatus_and_index.md` — apparatus, index, volume scope.
- `references/cost_profiles.md` — profiles, budgets, routing.
- `references/dharmamitra_ocr.md` — OCR a scan with the DharmaMitra wrapper.
- `references/case_netra_vol1.md` — worked example.
