#!/usr/bin/env python3
"""Create review chunks from chapter JSON files."""
import argparse
import json
import math
import os


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("chapters", nargs="+", help="chapter JSON files")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out-dir", default="work/review")
    ap.add_argument("--target", type=int, default=17000)
    ap.add_argument("--chapter-label", default=None)
    args = ap.parse_args()

    prompt = open(args.prompt, encoding="utf-8").read()
    # Use only the prompt body: everything after the first horizontal rule.
    if "\n---\n" in prompt:
        prompt = prompt.split("\n---\n", 1)[1].lstrip("\n")
    os.makedirs(args.out_dir, exist_ok=True)

    for path in args.chapters:
        data = json.load(open(path, encoding="utf-8"))
        units = data["units"]
        label = args.chapter_label or data.get("title_it") or f"capitolo {data.get('chapter')}"
        chunks, cur, size = [], [], 0
        for u in units:
            n = len(u["sanskrit"]) + len(u["italian"])
            if cur and size + n > args.target:
                chunks.append(cur)
                cur, size = [], 0
            cur.append(u)
            size += n
        if cur:
            chunks.append(cur)

        base = os.path.splitext(os.path.basename(path))[0]
        for i, chunk in enumerate(chunks, 1):
            suffix = chr(96 + i) if i <= 26 else str(i)
            out = os.path.join(args.out_dir, f"{base}_{suffix}.txt")
            header = (prompt.replace("{n}", str(len(chunk)))
                            .replace("{cap}", label)
                            .replace("{previous_summary}", "vedi unità precedenti"))
            with open(out, "w", encoding="utf-8") as f:
                f.write(header)
                for u in chunk:
                    f.write(f"\n[{u['id']} · {u['type']}]\n")
                    f.write(f"SA: {u['sanskrit']}\n")
                    f.write(f"IT: {u['italian']}\n")
            print(f"{out}: {len(chunk)} units")


if __name__ == "__main__":
    main()
