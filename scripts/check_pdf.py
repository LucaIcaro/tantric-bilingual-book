#!/usr/bin/env python3
"""Check a compiled PDF for overflow, blank pages and verso/recto label leaks."""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile


def pdftotext(pdf, mode):
    fd, path = tempfile.mkstemp(suffix=".txt")
    os.close(fd)
    cmd = ["pdftotext", "-bbox" if mode == "bbox" else "-layout", pdf, path]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        sys.exit("pdftotext not available or failed.")
    text = open(path, encoding="utf-8", errors="replace").read()
    os.unlink(path)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf")
    ap.add_argument("--manifest")
    ap.add_argument("--bottom-margin", type=float, default=24.0)
    ap.add_argument("--right-margin", type=float, default=25.0)
    args = ap.parse_args()

    layout = {}
    if args.manifest and os.path.exists(args.manifest):
        layout = json.load(open(args.manifest, encoding="utf-8")).get("layout", {})
    verso = layout.get("verso_label", "")
    recto = layout.get("recto_label", "")

    bbox = pdftotext(args.pdf, "bbox")
    pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>',
                       bbox, re.S)
    overflow = []
    for i, (w, h, body) in enumerate(pages, 1):
        ys = [float(x) for x in re.findall(r'yMax="([\d.]+)"', body)]
        xs = [float(x) for x in re.findall(r'xMax="([\d.]+)"', body)]
        if ys and max(ys) > float(h) - args.bottom_margin:
            overflow.append(("bottom", i))
        if xs and max(xs) > float(w) - args.right_margin:
            overflow.append(("right", i))

    text = pdftotext(args.pdf, "layout")
    tpages = text.split("\f")
    if tpages and not tpages[-1].strip():
        tpages.pop()
    blanks = [i for i, p in enumerate(tpages, 1)
              if len(" ".join(p.split())) < 5]
    mixed, parity = [], []
    if verso or recto:
        for i, p in enumerate(tpages, 1):
            has_v = verso in p if verso else False
            has_r = recto in p if recto else False
            if has_v and has_r:
                mixed.append(i)
            if has_v and i % 2 != 0:
                parity.append(("verso_on_odd", i))
            if has_r and i % 2 == 0:
                parity.append(("recto_on_even", i))

    print(f"pages: {len(pages)}")
    print(f"overflow: {overflow or 'none'}")
    print(f"blank pages: {blanks or 'none'}")
    if verso or recto:
        print(f"mixed source/target pages: {mixed or 'none'}")
        print(f"parity anomalies: {parity or 'none'}")

    failed = bool(overflow or mixed)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
