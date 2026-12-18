# Cost profiles and routing

Cost is controlled by matching model strength to risk, and by reviewing only
what automated checks cannot settle.

## Profiles

| profile | translation | review | use |
|---|---|---|---|
| **economy** | cheapest capable model for everything | risk-flagged chapters + a random sample | first draft, tight budget |
| **standard** (default) | cheap model for `mula`/ritual text; stronger model for dense commentary | every chapter, 12–18 k-char chunks | scholarly edition |
| **thorough** | strong model for all commentary | everything + independent spot-check | publication / critical edition |

“Cheap” and “strong” are roles, not fixed model names. Put the IDs in
`edition.json` or environment variables (see below). Use `opencode models` to
list what is available.

## What makes a chapter risky

- OCR coverage below 85 % or a unit below 50 %;
- many reconstructed verse numbers or unnumbered stanzas;
- long, dense commentary with technical compounds;
- lacunae, corrupt passages, or edition disputes;
- high terminology density (vimarśa, prakāśa, upādhi, pramātṛ, ...).

Risk-flagged chapters get review first; in `economy`, only these plus a
sample are reviewed.

## Soft caps, not truncation

- Translation: target 5–8 k chars, allow up to ~10 k to reach a clean
  boundary; never split a unit.
- Review: target 12–18 k chars, allow up to ~20 k; one unit of overlap and a
  short summary of the previous chunk.
- A chapter under 20 k is reviewed whole; above that, split at section
  boundaries.

Clean boundaries, a context card and a chapter-level consistency pass preserve
quality better than enlarging slices. A hard cap is an emergency measure, not
the default.

## Model configuration

Set roles in the manifest or environment:

```json
"models": {
  "translate_fast": "deepseek/deepseek-flash",
  "translate_dense": "deepseek/deepseek-v4-pro",
  "review": "google/gemini-3.1-pro-preview"
}
```

Environment overrides:

```bash
export TB_TRANSLATE_FAST=...
export TB_TRANSLATE_DENSE=...
export TB_REVIEW=...
```

Never hardcode prices or model IDs in scripts. `estimate_cost.py` accepts
rates via `--rate-in` / `--rate-out` and otherwise uses conservative defaults
that you should update.

## Cost ledger

Record actual usage after every paid phase:

```bash
python3 scripts/cost_ledger.py --add --phase review --chapter 7 \
  --model google/gemini-3.1-pro-preview --input-tokens 18000 --output-tokens 1500
```

`cost_ledger.py --report` prints per-chapter and per-phase totals and the
average cost per 1,000 characters. Recalibrate the next estimate from these
actuals rather than from static coefficients.
