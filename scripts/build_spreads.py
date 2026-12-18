#!/usr/bin/env python3
"""
DEPRECATED: use pack_spreads.py (manifest-driven, commentary splitting).

Dynamic Typographic Spread Packer for Bilingual Facing-Page Editions.
Calculates point budgets per page and groups consecutive verse/commentary units
into balanced spreads so that:
- Verso (even page) = Source Indic text (Sanskrit IAST/Devanagari, Hindi, Bengali)
- Recto (odd page) = Target translation (Italian, English, etc.)
- Facing pages end at the exact same textual boundary.
- Zero empty/sparse pages; optimal typographic density.
"""

import json, math, os, sys, argparse

def parse_args():
    parser = argparse.ArgumentParser(description="Pack bilingual units into facing-page spreads")
    parser.add_argument("--input", "-i", required=True, help="Input combined units JSON")
    parser.add_argument("--output", "-o", required=True, help="Output spreads JSON")
    parser.add_argument("--paper", "-p", choices=["a4", "a5", "b5"], default="a4", help="Paper size")
    parser.add_argument("--budget", "-b", type=float, default=None, help="Custom point budget per page")
    return parser.parse_args()

def get_budget(paper):
    # Printable height budget in points:
    # A4: 842pt height - 125pt (margins/headers/footers) = ~717pt. Safe budget = 580pt.
    # A5: 595pt height - 110pt = ~485pt. Safe budget = 390pt.
    # B5: 708pt height - 120pt = ~588pt. Safe budget = 480pt.
    budgets = {
        "a4": 580.0,
        "a5": 390.0,
        "b5": 480.0,
    }
    return budgets.get(paper, 580.0)

def est_height(u, lang, paper):
    text = u.get(lang, "").strip()
    is_verse = u.get("type") in ("mula", "mangala", "doha", "pada")
    
    # Characters per line depending on paper trim
    if paper == "a4":
        chars_per_line = 76 if is_verse else 85
        line_h = 16.0 if is_verse else 14.0
    elif paper == "a5":
        chars_per_line = 54 if is_verse else 62
        line_h = 14.5 if is_verse else 12.5
    else:  # b5
        chars_per_line = 65 if is_verse else 72
        line_h = 15.0 if is_verse else 13.0
    
    lines = 0
    for para in text.split("\n"):
        para = para.strip()
        if not para:
            continue
        lines += max(1, math.ceil(len(para) / chars_per_line))
    
    gap = 10.0 if is_verse else 6.0
    return lines * line_h + gap

def main():
    args = parse_args()
    data = json.load(open(args.input, encoding="utf-8"))
    units = data.get("units", [])
    if not units:
        print("Error: No units found in input JSON.", file=sys.stderr)
        sys.exit(1)
        
    max_height = args.budget if args.budget is not None else get_budget(args.paper)
    
    spreads = []
    curr_units = []
    curr_h_target = 0.0
    curr_h_source = 0.0
    
    # Auto-detect source and target keys
    sample = units[0]
    source_key = "sanskrit" if "sanskrit" in sample else ("indic" if "indic" in sample else "source")
    target_key = "italian" if "italian" in sample else ("translation" if "translation" in sample else "target")
    
    for u in units:
        h_t = est_height(u, target_key, args.paper)
        h_s = est_height(u, source_key, args.paper)
        
        # If adding this unit exceeds budget on either side, finalize current spread
        if curr_units and (curr_h_target + h_t > max_height or curr_h_source + h_s > max_height):
            spreads.append({
                "spread_index": len(spreads) + 1,
                "units": curr_units,
                "target_chars": sum(len(x.get(target_key, "")) for x in curr_units),
                "source_chars": sum(len(x.get(source_key, "")) for x in curr_units),
            })
            curr_units = [u]
            curr_h_target = h_t
            curr_h_source = h_s
        else:
            curr_units.append(u)
            curr_h_target += h_t
            curr_h_source += h_s
            
    if curr_units:
        spreads.append({
            "spread_index": len(spreads) + 1,
            "units": curr_units,
            "target_chars": sum(len(x.get(target_key, "")) for x in curr_units),
            "source_chars": sum(len(x.get(source_key, "")) for x in curr_units),
        })
        
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump({"paper": args.paper, "spreads": spreads}, f, ensure_ascii=False, indent=2)
        
    print(f"Packed {len(units)} units into {len(spreads)} balanced spreads ({args.paper.upper()} format) -> {args.output}")

if __name__ == "__main__":
    main()
