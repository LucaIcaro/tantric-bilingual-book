# Pipeline checklist

Use this as the definition of done. A chapter is not “done” until every box
is ticked or an explicit exception is written in the QA report.

## Phase 0 — Source audit

- [ ] If only a scan exists: OCR with `scripts/mitra_ocr.py`, split with
      `scripts/split_ocr_chapters.py`, spot-check pages against the scan.
- [ ] `edition.json` exists and validates.
- [ ] Chapter files match the manifest; character counts recorded.
- [ ] Verse numbers inventoried; missing/duplicated numbers listed.
- [ ] Colophon lines recorded; volume boundary confirmed.
- [ ] Total chapters of the work vs. chapters in this source checked.
- [ ] PDF↔book page offset recorded (if a scan is used).
- [ ] Cover/scope sentence decided (e.g. “Volume I · Capitoli I–XV”).

## Phase 1 — Plan

- [ ] Quality profile chosen (`economy`, `standard`, `thorough`).
- [ ] Batch grouping by character count/theme, not fixed pairs.
- [ ] Pre-flight estimate recorded; cap and confirmation rule agreed.
- [ ] Summary/description for every chapter drafted (for the index).

## Phase 2 — Slicing and brief

- [ ] Slices cut at unit boundaries, 5–8 k chars target.
- [ ] No single unit split.
- [ ] Context card for every slice (summary, previous 2 units, glossary).
- [ ] Translator brief and glossary fixed for the batch.

## Phase 3 — Translation

- [ ] One subagent per slice; only `partN.py` written.
- [ ] Every unit has non-empty source and translation.
- [ ] `UNCERTAIN` records every reconstructed verse number and doubtful reading.
- [ ] Mantras/bīja untranslated, in IAST.

## Phase 4 — Assembly and QA

- [ ] `build_chapter.py` succeeds; no duplicate ids; allowed types only.
- [ ] Verse sequence complete; duplicates and gaps explained.
- [ ] OCR 8-gram coverage ≥ 85 % overall; no unit below 50 % without a note.
- [ ] Glossary consistent; no Cyrillic characters.
- [ ] Chapter-level consistency pass done (terms, pronouns, transitions).

## Phase 5 — Scan verification

- [ ] Split verses and early/duplicated numbers checked against the page.
- [ ] Unnumbered stanzas assigned correctly.
- [ ] Running heads removed.
- [ ] Lacunae left unfilled and logged.

## Phase 6 — Review

- [ ] Review chunks 12–18 k chars, with overlap and prior-chunk summary.
- [ ] Every proposal verified against the printed text.
- [ ] Applied/rejected table with reasons in the QA report.
- [ ] Conjectures marked in the apparatus.

## Phase 7 — Apparatus

- [ ] One table per chapter, OCR → edition → place.
- [ ] Conjectures marked.
- [ ] Closing note lists unresolved readings.
- [ ] No mere word-division or sandhi normalizations.

## Phase 8 — Volume

- [ ] Spread packing: Italian-driven, only configured types split.
- [ ] Chapter title pages, rubrics, colophon.
- [ ] Index with 3–4-line descriptions and verified page numbers.
- [ ] Cover states volume/scope; note on other volumes.

## Phase 9 — PDF QA and delivery

- [ ] `check_pdf.py`: no overflow, no blank pages, correct labels.
- [ ] Page map recorded; index page numbers match.
- [ ] Sources tarball includes briefs, reviews, QA, manifest.
- [ ] Upload done; superseded outputs moved aside.
