#!/usr/bin/env python3
"""
Cleaner for Indic OCR and digitized tantric editions.
Strips page delimiters, running headers, stray page numbers,
and normalizes spacing while preserving verse numbering and metrical lines.
"""

import re, sys, argparse

def parse_args():
    parser = argparse.ArgumentParser(description="Clean raw OCR text of Indic/tantric manuscripts and editions")
    parser.add_argument("--input", "-i", required=True, help="Raw OCR text file")
    parser.add_argument("--output", "-o", required=True, help="Cleaned text file")
    parser.add_argument("--start", type=str, default=None, help="Regex pattern marking the start of text")
    parser.add_argument("--end", type=str, default=None, help="Regex pattern marking the end of text")
    return parser.parse_args()

def main():
    args = parse_args()
    with open(args.input, encoding="utf-8") as f:
        lines = f.readlines()

    start_idx = 0
    end_idx = len(lines)

    if args.start:
        start_pat = re.compile(args.start, re.IGNORECASE)
        for idx, line in enumerate(lines):
            if start_pat.search(line):
                start_idx = idx
                break

    if args.end:
        end_pat = re.compile(args.end, re.IGNORECASE)
        for idx in range(start_idx, len(lines)):
            if end_pat.search(lines[idx]):
                end_idx = idx + 1
                break

    chunk = lines[start_idx:end_idx]

    # Noise matchers
    noise_re = re.compile(r"^(END_OF_PAGE_\d+|OCR done with [^\n]*|empty page)$", re.IGNORECASE)
    page_num_re = re.compile(r"^\d{1,4}$")
    artefact_re = re.compile(r"^(\.\.\.+|[*#_—–-]+)$")
    running_header_re = re.compile(r"^(kāśmīra-saṃskṛtagranthāvaliḥ|granthāṅkaḥ|śrīnetra\w*|prathamaḥ pa\w*|dvitīyaḥ pa\w*|ta\d+|\d+)$", re.IGNORECASE)

    out = []
    for line in chunk:
        s = line.strip()
        if not s:
            continue
        if noise_re.match(s):
            continue
        if page_num_re.match(s):
            continue
        if artefact_re.match(s):
            continue
        if running_header_re.match(s):
            continue
        out.append(s)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(f"Cleaned {len(chunk)} lines -> {len(out)} lines written to {args.output}")

if __name__ == "__main__":
    main()
