#!/usr/bin/env python3
"""Assemble partN.py files into a normalized chapter JSON."""
import argparse
import glob
import importlib.util
import json
import os
import sys

TYPES = {"mula", "mangala", "uddyota", "commentary", "rubric", "variant"}


def load_part(path, idx):
    spec = importlib.util.spec_from_file_location(f"part_{idx}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    units = getattr(mod, "UNITS", None)
    if units is None:
        raise SystemExit(f"{path}: no UNITS")
    return units, getattr(mod, "UNCERTAIN", [])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chapter", type=int, required=True)
    ap.add_argument("--parts", nargs="+", required=True, help="part files or glob")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title-sa", default="")
    ap.add_argument("--title-it", default="")
    ap.add_argument("--subtitle-it", default="")
    ap.add_argument("--rubric", default=None, help="m0 source text")
    ap.add_argument("--rubric-it", default=None)
    args = ap.parse_args()

    paths = []
    for p in args.parts:
        paths.extend(sorted(glob.glob(p)))
    if not paths:
        sys.exit("No part files matched.")

    units, uncertain = [], []
    for i, p in enumerate(paths):
        u, unc = load_part(p, i)
        units.extend(u)
        uncertain.extend(unc)

    if args.rubric:
        units.insert(0, ("m0", "rubric", args.rubric,
                         args.rubric_it or args.rubric))

    ids = [u[0] for u in units]
    dups = sorted({i for i in ids if ids.count(i) > 1})
    if dups:
        sys.exit(f"duplicate ids: {dups}")
    bad = []
    for u in units:
        if len(u) != 4:
            sys.exit(f"malformed unit: {u!r}")
        if u[1] not in TYPES:
            bad.append(f"{u[0]}: type {u[1]!r}")
        if not str(u[2]).strip() or not str(u[3]).strip():
            bad.append(f"{u[0]}: empty text")
    if bad:
        sys.exit("invalid units:\n  " + "\n  ".join(bad))

    data = {
        "chapter": args.chapter,
        "title_sa": args.title_sa,
        "title_it": args.title_it,
        "subtitle_it": args.subtitle_it,
        "units": [{"id": i, "type": t, "sanskrit": sa.strip(), "italian": it.strip()}
                  for i, t, sa, it in units],
        "uncertain": [{"id": i, "note": n} for i, n in uncertain],
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    from collections import Counter
    print(f"{len(units)} units -> {args.out}")
    print("types:", dict(Counter(u[1] for u in units)))
    print("source chars:", sum(len(u[2]) for u in units))
    print("target chars:", sum(len(u[3]) for u in units))
    print("uncertain:", len(uncertain))


if __name__ == "__main__":
    main()
