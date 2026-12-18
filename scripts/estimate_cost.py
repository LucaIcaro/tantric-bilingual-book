#!/usr/bin/env python3
"""Pre-flight estimate for translation + review under a quality profile."""
import argparse
import json
import math
import os
import re
import sys

USD = {"USD": 1.0, "EUR": 0.95, "GBP": 0.79}
PROFILES = {"economy": 0.30, "standard": 1.00, "thorough": 1.30}


def env_rate(name, default):
    return float(os.environ.get(name, default))


def source_chars(manifest_path):
    man = json.load(open(manifest_path, encoding="utf-8"))
    chapters = man.get("chapters", [])
    total = 0
    if chapters:
        for c in chapters:
            p = c.get("ocr") or c.get("file")
            if p and os.path.exists(p):
                total += len(open(p, encoding="utf-8", errors="replace").read())
            else:
                j = c.get("json")
                if j and os.path.exists(j):
                    units = json.load(open(j, encoding="utf-8"))["units"]
                    total += sum(len(u["sanskrit"]) for u in units)
        if total:
            return man, total
    data_dir = man.get("paths", {}).get("data_dir", "data")
    for c in chapters:
        p = os.path.join(data_dir, f"chapter{c['number']}_combined.json")
        if os.path.exists(p):
            units = json.load(open(p, encoding="utf-8"))["units"]
            total += sum(len(u["sanskrit"]) for u in units)
    return man, total


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest")
    ap.add_argument("--profile", choices=PROFILES, default=None)
    ap.add_argument("--currency", choices=USD, default="USD")
    ap.add_argument("--chunk", type=int, default=16000)
    ap.add_argument("--review-words", type=int, default=1200)
    args = ap.parse_args()

    man, chars = source_chars(args.manifest)
    if not chars:
        sys.exit("No source characters found.")
    profile = args.profile or man.get("quality", {}).get("profile", "standard")
    review_fraction = PROFILES[profile]

    src_lang = str(man.get("language", {}).get("source", "")).lower()
    indic = src_lang.startswith(("sa-deva", "hi", "bn", "dev"))
    ratio = 2.0 if indic else 3.2
    t_in = chars / ratio
    t_out = t_in * 1.85

    chunks = max(1, math.ceil(chars / args.chunk))
    review_chunks = max(1, math.ceil(chunks * review_fraction))
    r_in = review_chunks * (args.chunk * 2 / ratio)
    r_out = review_chunks * (args.review_words * 1.4)

    tr_in = env_rate("TB_RATE_TRANSLATE_IN", 0.15)
    tr_out = env_rate("TB_RATE_TRANSLATE_OUT", 0.30)
    rv_in = env_rate("TB_RATE_REVIEW_IN", 1.25)
    rv_out = env_rate("TB_RATE_REVIEW_OUT", 5.00)

    tr_cost = t_in / 1e6 * tr_in + t_out / 1e6 * tr_out
    rv_cost = r_in / 1e6 * rv_in + r_out / 1e6 * rv_out
    total = tr_cost + rv_cost
    rate = USD[args.currency]
    sym = {"USD": "$", "EUR": "€", "GBP": "£"}[args.currency]

    nch = len(man.get("chapters", [])) or 1
    print(f"profile: {profile}   chapters: {nch}   source chars: {chars:,}")
    print(f"translation: {t_in:,.0f} in + {t_out:,.0f} out  ->  {sym}{tr_cost*rate:,.3f}")
    print(f"review:      {review_chunks} chunks, {r_in:,.0f} in + {r_out:,.0f} out"
          f"  ->  {sym}{rv_cost*rate:,.3f}")
    print(f"total: {sym}{total*rate:,.3f}  ({sym}{total*rate/nch:,.3f} per chapter)")
    print(f"per 1,000 chars: {sym}{total*rate/chars*1000:.4f}")
    print("\nRates are advisory; override with TB_RATE_* or update the script.")


if __name__ == "__main__":
    main()
