#!/usr/bin/env python3
"""Split a page-marked OCR file (DharmaMitra output) into chapter text files.

Example:
  python3 scripts/split_ocr_chapters.py --input book-ocr.txt \
      --out-dir work/chapters --pages "1:18-55,2:56-77,3:78-122"

Pages refer to END_OF_PAGE_NNN markers produced by mitra_ocr.py.
"""
import argparse
import json
import os
import re

NOISE = re.compile(r"^(END_OF_PAGE_\d+|OCR done with .*|empty page|\.{3,}|\*+|-+|—+)$")
PAGENUM = re.compile(r"^\d{1,3}$")


def read_pages(text):
    """Markers follow the text of the page they close: text before marker N is page N."""
    pages = {}
    parts = re.split(r"END_OF_PAGE_(\d+)", text)
    for i in range(1, len(parts) - 1, 2):
        num = int(parts[i])
        pages[num] = parts[i - 1]
    tail = parts[-1].strip()
    if tail and pages:
        pages[max(pages) + 1] = tail
    return pages


def clean_page(body, keep_markers=False):
    out = []
    for line in body.splitlines():
        s = line.strip()
        if not s:
            continue
        if not keep_markers and (NOISE.match(s) or PAGENUM.match(s)):
            continue
        out.append(s)
    return "\n".join(out)


def parse_spec(spec, default_start=1):
    out = []
    for token in [t.strip() for t in spec.split(",") if t.strip()]:
        if ":" in token:
            num, rng = token.split(":", 1)
            num = int(num)
        else:
            num, rng = len(out) + 1, token
        if "-" in rng:
            a, b = rng.split("-", 1)
            first = int(a)
            last = int(b) if b != "last" else None
        else:
            first = last = int(rng)
        out.append((num, first, last))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", "-i", required=True)
    ap.add_argument("--out-dir", "-o", default="work/chapters")
    ap.add_argument("--pages", required=True,
                    help='e.g. "1:18-55,2:56-77" or "18-55,56-77"')
    ap.add_argument("--prefix", default="ch")
    ap.add_argument("--keep-markers", action="store_true")
    args = ap.parse_args()

    text = open(args.input, encoding="utf-8", errors="replace").read()
    pages = read_pages(text)
    if not pages:
        raise SystemExit("No END_OF_PAGE_NNN markers found.")
    maxpage = max(pages)
    ranges = parse_spec(args.pages)
    os.makedirs(args.out_dir, exist_ok=True)

    index = []
    for num, first, last in ranges:
        last = maxpage if last is None else last
        body = "\n".join(clean_page(pages.get(p, ""), args.keep_markers)
                         for p in range(first, last + 1))
        body = re.sub(r"\n{3,}", "\n\n", body).strip() + "\n"
        path = os.path.join(args.out_dir, f"{args.prefix}{num:02d}.txt")
        open(path, "w", encoding="utf-8").write(body)
        index.append({"chapter": num, "ocr_pages": [first, last],
                      "chars": len(body), "words": len(body.split()),
                      "file": path})
        print(f"{args.prefix}{num:02d}: pp.{first}-{last}  {len(body):7,d} chars")

    with open(os.path.join(args.out_dir, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
