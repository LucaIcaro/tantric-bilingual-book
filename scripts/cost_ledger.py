#!/usr/bin/env python3
"""Record actual model usage and report costs per phase and chapter."""
import argparse
import json
import os
import sys
from collections import defaultdict

DEFAULT = "work/cost_ledger.json"


def load(path):
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    return {"entries": []}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ledger", default=DEFAULT)
    ap.add_argument("--add", action="store_true")
    ap.add_argument("--phase")
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--model", default="")
    ap.add_argument("--input-tokens", type=int, default=0)
    ap.add_argument("--output-tokens", type=int, default=0)
    ap.add_argument("--rate-in", type=float, default=0.0, help="USD per 1M input tokens")
    ap.add_argument("--rate-out", type=float, default=0.0, help="USD per 1M output tokens")
    ap.add_argument("--chars", type=int, default=0, help="source characters, for per-1k metric")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    data = load(args.ledger)
    if args.add:
        if not args.phase:
            sys.exit("--add requires --phase")
        cost = (args.input_tokens / 1e6 * args.rate_in
                + args.output_tokens / 1e6 * args.rate_out)
        data["entries"].append({
            "phase": args.phase, "chapter": args.chapter, "model": args.model,
            "input_tokens": args.input_tokens, "output_tokens": args.output_tokens,
            "rate_in": args.rate_in, "rate_out": args.rate_out,
            "cost_usd": round(cost, 6), "chars": args.chars,
        })
        os.makedirs(os.path.dirname(os.path.abspath(args.ledger)), exist_ok=True)
        json.dump(data, open(args.ledger, "w", encoding="utf-8"), indent=2)
        print(f"added {args.phase} ch.{args.chapter}: ${cost:.4f}")

    if args.report or not args.add:
        entries = data["entries"]
        if not entries:
            print("ledger empty")
            return
        by_phase = defaultdict(lambda: [0, 0.0])
        by_chapter = defaultdict(float)
        for e in entries:
            by_phase[e["phase"]][0] += e["input_tokens"] + e["output_tokens"]
            by_phase[e["phase"]][1] += e["cost_usd"]
            by_chapter[e.get("chapter") or 0] += e["cost_usd"]
        print(f"{'phase':<14} {'tokens':>10} {'USD':>9}")
        for phase, (tok, cost) in by_phase.items():
            print(f"{phase:<14} {tok:>10} {cost:>9.4f}")
        print(f"{'TOTAL':<14} {sum(v[0] for v in by_phase.values()):>10} "
              f"{sum(v[1] for v in by_phase.values()):>9.4f}")
        print("\nby chapter:")
        for ch in sorted(by_chapter):
            print(f"  {ch:>3}: ${by_chapter[ch]:.4f}")
        chars = sum(e.get("chars", 0) for e in entries)
        total = sum(v[1] for v in by_phase.values())
        if chars:
            print(f"\nactual: ${total / chars * 1000:.4f} per 1,000 source chars")


if __name__ == "__main__":
    main()
