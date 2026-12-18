#!/usr/bin/env python3
"""
Smart Router for Indic / Tantric Texts (Multi-Provider: Gemini & DeepSeek).
Inspects segmented text units and routes them to the optimal model tier:
- Tier 1 (Flash): Root verses, mantras, dhyāna-ślokas, stotras, ritual lists, nyāsa directions (~80% of tantric encyclopedias).
- Tier 2 (Pro): Dense philosophical prose, grammatical etymologies (nirvacana), sectarian debates.

Supports provider families:
- 'gemini': Tier 1 = google/gemini-2.5-flash-lite, Tier 2 = google/gemini-pro-latest
- 'deepseek': Tier 1 = deepseek/deepseek-flash, Tier 2 = deepseek/deepseek-v4-pro
- 'hybrid' (Best-of-Both): Tier 1 = google/gemini-2.5-flash-lite, Tier 2 = deepseek/deepseek-v4-pro
"""

import sys, json, os, re, argparse

# Optional legacy router. Model IDs are read from the environment so the
# script does not hardcode an expired catalogue. Use only for verse-heavy texts.
_T1 = os.environ.get("TB_TRANSLATE_FAST", "deepseek/deepseek-flash")
_T2 = os.environ.get("TB_TRANSLATE_DENSE", "deepseek/deepseek-v4-pro")
PROVIDER_MODELS = {
    "gemini": {"tier1": _T1, "tier2": _T2, "name": "Gemini ecosystem"},
    "deepseek": {"tier1": _T1, "tier2": _T2, "name": "DeepSeek ecosystem"},
    "hybrid": {"tier1": _T1, "tier2": _T2, "name": "Cross-provider"},
}

def parse_args():
    parser = argparse.ArgumentParser(description="Classify text units into Tier 1 (Flash) or Tier 2 (Pro) across Gemini and DeepSeek")
    parser.add_argument("--input", "-i", required=True, help="Input units JSON file")
    parser.add_argument("--output", "-o", required=True, help="Output routed JSON file")
    parser.add_argument("--provider", "-p", choices=["gemini", "deepseek", "hybrid"], default="hybrid",
                        help="Provider family to use: 'gemini', 'deepseek', or 'hybrid' (default: hybrid)")
    parser.add_argument("--tier1-model", default=None, help="Explicit Tier 1 model ID override")
    parser.add_argument("--tier2-model", default=None, help="Explicit Tier 2 model ID override")
    parser.add_argument("--force-tier", choices=["1", "2"], default=None, help="Force all units to Tier 1 or 2")
    return parser.parse_args()

# Keywords indicating complex scholastic commentary in Sanskrit
PHILOSOPHICAL_KEYWORDS = [
    r"\bpratyabhijñ", r"\bvimarśa", r"\bsamāveśa", r"\bprakāśātma", r"\bvigraha\b",
    r"\bpāṇini", r"\bsūtre", r"\babhidheya", r"\bpramāṇa", r"\bprameya", r"\bpramātṛ",
    r"\badvaya\b", r"\bparamārtha", r"\bniṣkala\b", r"\bupādhi\b", r"\bcaitanya\b"
]

def classify_unit(u):
    u_type = u.get("type", "uddyota").lower()
    text = u.get("sanskrit", "") or u.get("source", "")
    
    # 1. All verses, mantras, invocations, and short transitions are ROUTINE (Tier 1)
    if u_type in ("mula", "mangala", "doha", "pada", "mantra"):
        return "tier1", "Metrical verse / mantra: standard syntax, optimal for Tier 1"
        
    if len(text.strip()) <= 150:
        return "tier1", "Short transition / formula: optimal for Tier 1"
        
    # 2. Check for philosophical depth in commentary
    matches = sum(1 for kw in PHILOSOPHICAL_KEYWORDS if re.search(kw, text, re.IGNORECASE))
    
    # Long prose commentary with multiple technical terms -> Tier 2
    if len(text) > 400 and matches >= 2:
        return "tier2", f"Dense philosophical commentary ({matches} technical concepts detected): routed to Tier 2"
        
    return "tier1", "Standard commentary / ritual gloss: optimal for Tier 1"

def main():
    args = parse_args()
    data = json.load(open(args.input, encoding="utf-8"))
    units = data.get("units", [])
    
    prov_cfg = PROVIDER_MODELS.get(args.provider, PROVIDER_MODELS["hybrid"])
    t1_model = args.tier1_model or prov_cfg["tier1"]
    t2_model = args.tier2_model or prov_cfg["tier2"]
    
    t1_count = 0
    t2_count = 0
    
    for u in units:
        if args.force_tier == "1":
            tier, reason = "tier1", "User forced Tier 1"
        elif args.force_tier == "2":
            tier, reason = "tier2", "User forced Tier 2"
        else:
            tier, reason = classify_unit(u)
            
        u["assigned_tier"] = tier
        u["assigned_model"] = t1_model if tier == "tier1" else t2_model
        u["routing_reason"] = reason
        
        if tier == "tier1":
            t1_count += 1
        else:
            t2_count += 1
            
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        
    total = len(units)
    p1 = (t1_count / total * 100) if total else 0
    p2 = (t2_count / total * 100) if total else 0
    print("=" * 72)
    print(f" 🔀 SMART ROUTER (Provider: {prov_cfg['name']})")
    print("=" * 72)
    print(f" Totale unità analizzate: {total}")
    print(f" - Tier 1 [{t1_model}]: {t1_count} unità ({p1:.1f}%)")
    print(f" - Tier 2 [{t2_model}]: {t2_count} unità ({p2:.1f}%)")
    print(f" Configurazione salvata in: {args.output}")
    print("=" * 72)

if __name__ == "__main__":
    main()
