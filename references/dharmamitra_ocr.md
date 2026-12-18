# OCR from a scan with DharmaMitra

When the source is a scanned PDF and there is no usable text layer, use the
bundled wrapper `scripts/mitra_ocr.py`. It splits the PDF into chunks, submits
them one at a time to the DharmaMitra OCR API, polls until completion, and
combines the page-marked text.

The service accepts up to **20 pages per request** and **one job at a time**;
the wrapper handles both limits.

## Setup

```bash
python3 -m venv .venv-ocr
.venv-ocr/bin/pip install -r scripts/requirements-ocr.txt
```

Requires: `pypdf>=6.0`, `requests>=2.31`, network access to
`dharmamitra.org`. The PDF is uploaded to the remote service: do not send a
scan you are not allowed to share.

## Run

```bash
.venv-ocr/bin/python scripts/mitra_ocr.py scan.pdf \
  -o work/scan-ocr.txt \
  --model gemini-mitra \
  --devanagari
```

Options:

- `--range 15-80` (or `15-last`, `-80`): OCR only part of the PDF;
- `--chunk-size N`: pages per request (max 20, default 20);
- `--model gemini-mitra|bdrc-mitra|surya-mitra|auto`;
- `--devanagari` / `--tibetan`: transliterate to IAST or Wylie;
- `--instruction TEXT`: custom instruction for the model;
- `--poll-interval N`: seconds between polls (default 60);
- `--retries N`, `--skip-failed`;
- `--dry-run`: split only, no upload.

Combine separately processed parts:

```bash
.venv-ocr/bin/python scripts/mitra_ocr.py \
  --combine work/part1-ocr.txt work/part2-ocr.txt work/part3-ocr.txt \
  -o work/scan-ocr.txt
```

## Output

Pages are separated by `END_OF_PAGE_NNN` markers, renumbered to match the
original PDF (also across chunks and `--range`).

## Split into chapter files

Once the chapter page ranges are known from the scan or the edition’s index,
split the combined OCR into `work/chapters/chNN.txt`:

```bash
python3 scripts/split_ocr_chapters.py \
  --input work/scan-ocr.txt \
  --out-dir work/chapters \
  --pages "1:18-55,2:56-77,3:78-122"
```

Each `a:b-c` means chapter `a`, OCR pages `b`–`c`. The script strips
`END_OF_PAGE` markers, page numbers and noise lines, and writes
`work/chapters/index.json`.

Alternatively use `--keep-markers` to retain page markers while translating.

## Pipeline handoff

1. OCR the scan → `work/scan-ocr.txt`.
2. Split → `work/chapters/chNN.txt` (or use your own chapter files).
3. List chapters and page ranges in `edition.json`.
4. Run `audit_source.py --manifest edition.json`.
5. Continue with batching, translation and review as usual.

Check a few OCR pages against the scan before translating: OCR may merge
words, drop verse numbers, or misread running heads. Record the PDF↔book page
offset in `edition.json` (`source.page_offset`) so structural checks can
locate the printed page quickly.
