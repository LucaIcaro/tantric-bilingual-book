#!/usr/bin/env python3
"""QA a chapter JSON: sequence, coverage, duplicates, glossary, script hygiene."""
import argparse
import json
import re
import sys
from collections import Counter

KEEP = "0-9A-Za-zĀāĪīŪūṚṛṜṝḶḸḤḥṂṃṆṇṄṅÑñṬṭḌḍŚśṢṣ"


def norm(s):
    s = s.replace("\u00ad", "").replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(rf"[^{KEEP}]", "", s).lower()


def verse_numbers(units):
    return [int(n) for u in units if u["type"] == "mula"
            for n in re.findall(r"\|\|\s*(\d+)\s*\|\|", u["sanskrit"])]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("chapter_json")
    ap.add_argument("--ocr", required=True)
    ap.add_argument("--min-support", type=float, default=0.5)
    ap.add_argument("--min-coverage", type=float, default=0.85)
    ap.add_argument("--terms", default="", help="netra=Occhio,bīja=bīja")
    ap.add_argument("--json-out")
    args = ap.parse_args()

    data = json.load(open(args.chapter_json, encoding="utf-8"))
    units = data["units"]
    ocr = norm(open(args.ocr, encoding="utf-8", errors="replace").read())

    ids = [u["id"] for u in units]
    dups = sorted({i for i in ids if ids.count(i) > 1})
    empty = [u["id"] for u in units if not u["sanskrit"].strip() or not u["italian"].strip()]
    cyr = [u["id"] for u in units if re.search(r"[\u0400-\u04FF]", u["sanskrit"] + u["italian"])]

    nums = verse_numbers(units)
    vdups = sorted({n for n in nums if nums.count(n) > 1})
    mx = max(nums) if nums else 0
    missing = [n for n in range(1, mx + 1) if n not in nums] if nums else []

    joined = norm("".join(u["sanskrit"] for u in units))
    grams = {ocr[i:i + 8] for i in range(0, len(ocr) - 8, 2)}
    coverage = (sum(1 for g in grams if g in joined) / len(grams)) if grams else 0.0

    weak = []
    for u in units:
        s = norm(u["sanskrit"])
        if len(s) < 40:
            continue
        gg = [s[i:i + 8] for i in range(0, len(s) - 7, 3)]
        share = sum(1 for g in gg if g in ocr) / len(gg) if gg else 1.0
        if share < args.min_support:
            weak.append({"id": u["id"], "type": u["type"], "support": round(share, 3)})

    glossary = {}
    for pair in [p for p in args.terms.split(",") if "=" in p]:
        src, target = pair.split("=", 1)
        glossary[src.strip()] = target.strip()

    hard = bool(dups or empty or missing)
    warnings = []
    if cyr:
        warnings.append(f"Cyrillic characters in {cyr}")
    if coverage < args.min_coverage:
        warnings.append(f"OCR coverage {coverage:.1%} < {args.min_coverage:.0%}")
    if vdups:
        warnings.append(f"duplicate verse numbers {vdups}")
    if weak:
        warnings.append(f"{len(weak)} units below support {args.min_support}")

    report = {
        "chapter": data.get("chapter"),
        "units": len(units),
        "types": dict(Counter(u["type"] for u in units)),
        "verses": {"max": mx, "count": len(nums), "missing": missing, "duplicates": vdups},
        "duplicate_ids": dups,
        "empty": empty,
        "cyrillic": cyr,
        "coverage": round(coverage, 3),
        "weak_units": weak,
        "glossary": glossary,
        "ok": not hard,
        "warnings": warnings,
    }

    if args.json_out:
        json.dump(report, open(args.json_out, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)

    print(f"chapter {report['chapter']}: {len(units)} units {report['types']}")
    print(f"verses: 1..{mx} ({len(nums)}), missing={missing}, dup={vdups}")
    print(f"coverage: {coverage:.1%}; weak units: {len(weak)}")
    if dups:
        print("duplicate ids:", dups)
    if empty:
        print("empty units:", empty)
    for w in warnings:
        print("warning:", w)
    print("OK" if not hard else "FAILED")
    sys.exit(0 if not hard else 1)


if __name__ == "__main__":
    main()
