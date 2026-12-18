#!/usr/bin/env python3
"""Audit an edition source: chapters, characters, verse numbers, colophons, scope."""
import argparse
import glob
import json
import os
import re
import sys

VERSE = re.compile(r"\|\|\s*(\d+)\s*\|\|")


def load_manifest(path):
    if not path:
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def chapter_files(manifest, ocr_dir, pattern):
    chapters = manifest.get("chapters") or []
    if chapters:
        return [(c.get("number"), c.get("ocr") or c.get("file")) for c in chapters]
    d = ocr_dir or manifest.get("source", {}).get("ocr_dir", "work/chapters")
    pat = pattern or manifest.get("source", {}).get("chapter_glob", "ch*.txt")
    files = sorted(glob.glob(os.path.join(d, pat)))
    return [(i + 1, f) for i, f in enumerate(files)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", "-m", default="edition.json")
    ap.add_argument("--ocr-dir")
    ap.add_argument("--pattern")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict-numbers", action="store_true",
                    help="warn on repeated numbers and gaps (noisy for gloss echoes)")
    args = ap.parse_args()

    manifest = load_manifest(args.manifest) if os.path.exists(args.manifest) else {}
    items = chapter_files(manifest, args.ocr_dir, args.pattern)
    if not items:
        sys.exit("No chapter files found.")

    scope = manifest.get("scope", {})
    total = scope.get("total_chapters")
    included = scope.get("chapters")
    rows, warnings = [], []

    for number, path in items:
        if not path or not os.path.exists(path):
            warnings.append(f"chapter {number}: missing file {path}")
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        nums = [int(n) for n in VERSE.findall(text)]
        unique = sorted(set(nums))
        dups = sorted({n for n in nums if nums.count(n) > 1}) if args.strict_numbers else []
        mx = max(nums) if nums else 0
        expected = next((c.get("verses") for c in (manifest.get("chapters") or [])
                         if c.get("number") == number), None)
        gaps = ([n for n in range(1, expected + 1) if n not in unique]
                if expected else [])
        colophon = ""
        for line in reversed(text.strip().splitlines()[-15:]):
            low = line.lower()
            if ("iti śrī" in low or "samāpta" in low
                    or re.search(r"(adhikāra|paṭala|āhnika|adhyāya)", low)):
                colophon = " ".join(line.split())
                break
        first = " ".join(text.strip().splitlines()[0].split())[:60] if text.strip() else ""
        rows.append({
            "chapter": number, "file": path,
            "chars": len(text), "lines": text.count("\n") + 1,
            "verses": len(nums), "unique_verses": len(unique), "max_verse": mx,
            "duplicates": dups, "gaps": gaps,
            "first": first, "colophon": colophon,
        })
        if gaps:
            warnings.append(f"chapter {number}: missing verse numbers {gaps}")
        if not colophon:
            warnings.append(f"chapter {number}: no colophon found in last lines")

    if included and len(items) != (included[1] - included[0] + 1):
        warnings.append(
            f"manifest says chapters {included[0]}–{included[1]} "
            f"({included[1]-included[0]+1}), found {len(items)} files"
        )
    if total and included and included[1] < total:
        warnings.append(
            f"SCOPE: source covers chapters {included[0]}–{included[1]} of {total}. "
            "State the volume on the cover and name the missing volume."
        )

    if args.json:
        print(json.dumps({"rows": rows, "warnings": warnings}, ensure_ascii=False, indent=2))
        return

    print(f"{'ch':>3}  {'chars':>6}  {'vv':>3}  {'max':>3}  {'dups':<8}  file")
    for r in rows:
        print(f"{r['chapter']:>3}  {r['chars']:>6}  {r['verses']:>3}  {r['max_verse']:>3}  "
              f"{','.join(map(str, r['duplicates'])) or '-':<8}  {r['file']}")
    print(f"\nTotal characters: {sum(r['chars'] for r in rows)}")
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(" -", w)


if __name__ == "__main__":
    main()
