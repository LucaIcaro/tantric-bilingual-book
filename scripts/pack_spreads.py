#!/usr/bin/env python3
"""Pack chapter units into facing-page spreads (target-driven height)."""
import argparse
import json
import math
import os
import re

BUDGETS = {"a4": 580.0, "a5": 495.0, "b5": 520.0}
# characters per line / line height / gap, by paper and unit kind
METRICS = {
    "a4": {"verse": (76, 16.0, 8.0), "prose": (88, 14.0, 5.0)},
    "a5": {"verse": (54, 17.7, 6.0), "prose": (66, 16.1, 3.0)},
    "b5": {"verse": (64, 16.5, 7.0), "prose": (76, 14.5, 4.0)},
}
MIN_FILL, MIN_PART = 60.0, 40


def is_verse(t):
    return t in ("mula", "mangala")


def est_height(text, cpl, line_h, gap):
    lines = 0
    for para in str(text).split("\n"):
        para = para.strip()
        if para:
            lines += max(1, math.ceil(len(para) / cpl))
    return lines * line_h + gap


def h_it(u, paper):
    verse = is_verse(u["type"])
    cpl, lh, gap = METRICS[paper]["verse" if verse else "prose"]
    return est_height(u["italian"], cpl, lh, gap)


def h_sa(u, paper):
    verse = is_verse(u["type"])
    cpl, lh, gap = METRICS[paper]["verse" if verse else "prose"]
    return est_height(u["sanskrit"], cpl, lh, gap)


def split_at(text, frac):
    text = text.strip()
    if len(text) < 2 * MIN_PART:
        return text, ""
    target = len(text) * frac
    best = None
    for m in re.finditer(r"(?<=[.;:!?|—,>])\s+", text):
        pos = m.end()
        if pos < MIN_PART or len(text) - pos < MIN_PART:
            continue
        score = abs(pos - target)
        if best is None or score < best[0]:
            best = (score, pos)
    if best is None:
        return text, ""
    pos = best[1]
    return text[:pos].strip(), text[pos:].strip()


def split_unit(u, frac):
    sa1, sa2 = split_at(u["sanskrit"], frac)
    it1, it2 = split_at(u["italian"], frac)
    if not sa2 or not it2:
        return None
    return (
        {"id": u["id"] + "a", "type": u["type"], "sanskrit": sa1, "italian": it1},
        {"id": u["id"] + "b", "type": u["type"], "sanskrit": sa2, "italian": it2},
    )


def pack(units, paper, limit, split_types):
    flat = [{"id": u["id"], "type": u["type"],
             "sanskrit": u["sanskrit"].strip(), "italian": u["italian"].strip()}
            for u in units]
    spreads, cur = [], []
    cur_it = cur_sa = 0.0
    i = 0
    while i < len(flat):
        u = flat[i]
        u_it, u_sa = h_it(u, paper), h_sa(u, paper)
        if not cur:
            cur, cur_it, cur_sa = [u], u_it, u_sa
            i += 1
            continue
        if cur_it + u_it <= limit and cur_sa + u_sa <= limit:
            cur.append(u); cur_it += u_it; cur_sa += u_sa; i += 1
            continue
        rem_it = limit - cur_it
        split_done = False
        if u["type"] in split_types and rem_it >= MIN_FILL and len(u["italian"]) > 2 * MIN_PART:
            desired = min(0.90, max(0.15, rem_it / u_it * 0.98))
            for frac in (desired, 0.80, 0.70, 0.60, 0.50, 0.40, 0.30):
                if frac > desired:
                    continue
                parts = split_unit(u, frac)
                if not parts:
                    continue
                p1, p2 = parts
                if (h_it(p1, paper) <= rem_it + 4
                        and h_sa(p1, paper) <= limit - cur_sa + 4
                        and h_it(p2, paper) > 25 and h_sa(p2, paper) > 12):
                    cur.append(p1); spreads.append(cur)
                    cur, cur_it, cur_sa = [], 0.0, 0.0
                    flat[i] = p2
                    split_done = True
                    break
        if split_done:
            continue
        spreads.append(cur)
        cur, cur_it, cur_sa = [], 0.0, 0.0
    if cur:
        spreads.append(cur)

    def sh(sp):
        return max(sum(h_it(x, paper) for x in sp), sum(h_sa(x, paper) for x in sp))

    merged = True
    while merged:
        merged = False
        for j in range(len(spreads) - 1, 0, -1):
            if sh(spreads[j]) < 0.40 * limit and sh(spreads[j - 1]) + sh(spreads[j]) <= limit:
                spreads[j - 1].extend(spreads.pop(j))
                merged = True
                break
    return spreads


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", "-m", required=True)
    ap.add_argument("--out", "-o", required=True)
    ap.add_argument("--paper", choices=["a4", "a5", "b5"], default=None)
    ap.add_argument("--limit", type=float, default=None)
    ap.add_argument("--chapter1-spreads", default=None)
    args = ap.parse_args()

    man = json.load(open(args.manifest, encoding="utf-8"))
    layout = man.get("layout", {})
    paper = args.paper or layout.get("trim", "a5")
    limit = args.limit or layout.get("page_budget_pt") or BUDGETS.get(paper, 495.0)
    split_types = set(layout.get("split_types", ["uddyota"]))
    data_dir = man.get("paths", {}).get("data_dir", "data")
    chapters_meta = man.get("chapters", [])
    if not chapters_meta:
        raise SystemExit("manifest has no chapters[]")

    chapters = []
    for meta in chapters_meta:
        n = meta["number"]
        path = meta.get("json") or os.path.join(data_dir, f"chapter{n}_combined.json")
        units = json.load(open(path, encoding="utf-8"))["units"]
        if n == 1 and args.chapter1_spreads and os.path.exists(args.chapter1_spreads):
            spreads = json.load(open(args.chapter1_spreads, encoding="utf-8"))["spreads"]
        else:
            spreads = pack(units, paper, limit, split_types)
        norm = []
        for sp in spreads:
            usp = sp["units"] if isinstance(sp, dict) else sp
            for u in usp:
                if u["id"] == "m0":
                    u["type"] = "rubric"
            norm.append({"spread_index": len(norm) + 1, "units": usp,
                         "it_chars": sum(len(x["italian"]) for x in usp),
                         "sans_chars": sum(len(x["sanskrit"]) for x in usp)})
        chapters.append({
            "number": n,
            "title_it": meta.get("title_it", f"Capitolo {n}"),
            "title_sa": meta.get("title_sa", ""),
            "subtitle_it": meta.get("subtitle_it", ""),
            "spreads": norm,
        })
        print(f"chapter {n}: {len(norm)} spreads")

    book = man.get("book", {})
    book.setdefault("title", man.get("title", "Bilingual edition"))
    book.setdefault("subtitle", man.get("subtitle", ""))
    book.setdefault("series", man.get("edition", ""))
    book.setdefault("volume", man.get("scope", {}).get("volume", ""))
    book.setdefault("chapters_label", f"Chapters {chapters[0]['number']}–{chapters[-1]['number']}")
    book.setdefault("chapter_names", "")
    book.setdefault("source_note", "")
    book.setdefault("colophon", "")
    book.setdefault("colophon_final", "")
    book.setdefault("index_title", "Indice dei capitoli")
    book.setdefault("index_subtitle", "")
    book.setdefault("apparatus_title", "Discrepanze fra OCR ed edizione")
    book.setdefault("apparatus_intro", "")
    book.setdefault("apparatus_note", "")

    per_page = int(man.get("index_per_page", 5))
    index = man.get("index", [])
    index_pages = [index[i:i + per_page] for i in range(0, len(index), per_page)]

    out = {
        "paper": paper,
        "max_height_pt": limit,
        "source_label": layout.get("verso_label", "IAST"),
        "target_label": layout.get("recto_label", "Traduzione"),
        "book": book,
        "index_pages": index_pages,
        "apparatus": man.get("apparatus"),
        "chapters": chapters,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump(out, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("spreads total:", sum(len(c["spreads"]) for c in chapters))


if __name__ == "__main__":
    main()
