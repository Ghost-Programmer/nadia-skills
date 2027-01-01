#!/usr/bin/env python3
"""
Multi-Layer Medication Interaction, Duplicate Therapy & Allergy Screening CLI for Nadia.
Uses active NLM RxNorm, NLM RxClass, and openFDA Drug Labeling APIs
(replacing the permanently discontinued legacy NLM RxNav Interaction API).
Optionally reads nadia.prop.openfda.apiKey from ~/.nadia/nadia.properties (or FDA_API_KEY).
"""

import argparse
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

RXNAV_BASE = "https://rxnav.nlm.nih.gov/REST"
OPENFDA_LABEL_URL = "https://api.fda.gov/drug/label.json"
DAILYMED_WEB = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid="
USER_AGENT = "Nadia-Agent-DrugInteractions/1.0"

HIGH_SEVERITY_CUES = [
    "contraindicated",
    "do not use",
    "avoid concomitant",
    "fatal",
    "life-threatening",
    "boxed warning",
    "major bleeding",
    "hemorrhage",
    "serotonin syndrome",
    "qt prolongation",
    "torsades",
    "severe hyperkalemia",
    "rhabdomyolysis",
    "respiratory depression",
    "lactic acidosis",
    "nephrotoxicity",
    "hepatotoxicity",
]

MODERATE_SEVERITY_CUES = [
    "monitor",
    "caution",
    "adjust dose",
    "dose adjustment",
    "bleeding",
    "bleed",
    "increase",
    "decrease",
    "potentiate",
    "enhance",
    "toxicity",
    "hypotension",
    "hypoglycemia",
    "hyperkalemia",
    "renal",
    "inr",
    "prothrombin",
]

# Common clinical drug-class keywords derived from RxClass names for cross-matching FDA labels
CLASS_LABEL_SYNONYMS = {
    "nonsteroidal anti-inflammatory": ["nsaid", "nsaids", "nonsteroidal anti-inflammatory", "non-steroidal anti-inflammatory"],
    "anti-inflammatory": ["nsaid", "nsaids", "nonsteroidal anti-inflammatory"],
    "salicylate": ["salicylate", "salicylates", "aspirin"],
    "angiotensin converting enzyme inhibitor": ["ace inhibitor", "ace inhibitors", "angiotensin-converting enzyme"],
    "angiotensin 2 receptor blocker": ["arb", "arbs", "angiotensin receptor blocker", "angiotensin ii receptor"],
    "vitamin k antagonist": ["anticoagulant", "anticoagulants", "warfarin", "coumarin"],
    "anticoagulant": ["anticoagulant", "anticoagulants", "blood thinner"],
    "platelet aggregation inhibitor": ["antiplatelet", "antiplatelets", "platelet aggregation inhibitor"],
    "selective serotonin reuptake inhibitor": ["ssri", "ssris", "serotonergic", "selective serotonin reuptake"],
    "serotonin and norepinephrine reuptake inhibitor": ["snri", "snris", "serotonergic"],
    "hmg-coa reductase inhibitor": ["statin", "statins", "hmg-coa reductase"],
    "beta-adrenergic blocker": ["beta-blocker", "beta-blockers", "beta blocker", "beta-adrenergic"],
    "calcium channel blocker": ["calcium channel blocker", "calcium channel blockers"],
    "thiazide": ["thiazide", "diuretic", "diuretics"],
    "loop diuretic": ["loop diuretic", "diuretic", "diuretics"],
    "potassium-sparing": ["potassium-sparing", "potassium", "diuretic"],
    "opioid": ["opioid", "opioids", "narcotic", "cns depressant"],
    "benzodiazepine": ["benzodiazepine", "benzodiazepines", "cns depressant"],
    "proton pump inhibitor": ["proton pump inhibitor", "ppi", "ppis", "gastric ph"],
    "fluoroquinolone": ["fluoroquinolone", "fluoroquinolones", "quinolone"],
    "macrolide": ["macrolide", "macrolides", "cyp3a4 inhibitor"],
    "azole": ["azole", "antifungal", "cyp3a4 inhibitor"],
    "corticosteroid": ["corticosteroid", "corticosteroids", "steroid", "steroids"],
    "sulfonylurea": ["sulfonylurea", "sulfonylureas", "hypoglycemic"],
    "biguanide": ["biguanide", "metformin"],
    "monoamine oxidase": ["maoi", "maois", "monoamine oxidase"],
}

ALLERGY_CROSS_REACTIVITY = {
    "penicillin": ["penicillin", "beta-lactam", "amoxicillin", "ampicillin", "piperacillin", "dicloxacillin", "nafcillin", "oxacillin", "cephalosporin", "carbapenem"],
    "amoxicillin": ["penicillin", "beta-lactam", "amoxicillin", "ampicillin", "cephalosporin"],
    "beta-lactam": ["penicillin", "beta-lactam", "cephalosporin", "carbapenem"],
    "sulfa": ["sulfonamide", "sulfa", "sulfamethoxazole", "sulfadiazine", "sulfasalazine", "sulfisoxazole", "thiazide", "furosemide", "celecoxib", "acetazolamide", "sulfonylurea"],
    "sulfonamide": ["sulfonamide", "sulfa", "sulfamethoxazole", "sulfadiazine", "sulfasalazine", "thiazide", "furosemide", "celecoxib"],
    "aspirin": ["aspirin", "salicylate", "nsaid", "nonsteroidal anti-inflammatory", "ibuprofen", "naproxen", "ketorolac", "diclofenac", "meloxicam", "celecoxib"],
    "nsaid": ["nsaid", "nonsteroidal anti-inflammatory", "salicylate", "aspirin", "ibuprofen", "naproxen", "ketorolac", "diclofenac", "indomethacin", "meloxicam", "celecoxib"],
    "cephalosporin": ["cephalosporin", "beta-lactam", "penicillin", "cefazolin", "cephalexin", "ceftriaxone", "cefdinir"],
    "opioid": ["opioid", "morphine", "codeine", "oxycodone", "hydrocodone", "hydromorphone", "fentanyl", "tramadol"],
    "codeine": ["codeine", "morphine", "opioid", "hydrocodone", "oxycodone"],
    "statin": ["statin", "hmg-coa reductase", "atorvastatin", "simvastatin", "rosuvastatin", "pravastatin", "lovastatin"],
    "ace inhibitor": ["ace inhibitor", "angiotensin-converting enzyme", "angioedema", "lisinopril", "enalapril", "ramipril", "benazepril"],
    "iodine": ["iodine", "iodinated", "contrast", "amiodarone", "povidone"],
    "latex": ["latex", "natural rubber"],
}


def load_nadia_property(prop_key: str, env_fallback: str = "") -> str:
    props_file = Path.home() / ".nadia" / "nadia.properties"
    if props_file.exists():
        try:
            for raw_line in props_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                if k.strip() == prop_key:
                    val = v.strip().replace("\\:", ":")
                    if val:
                        return val
        except Exception:
            pass
    return os.environ.get(env_fallback, "") if env_fallback else ""


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def resolve_drug_profile(drug_input: str) -> dict:
    name = drug_input.strip()
    rxcui = ""
    canonical_name = name
    tty = ""

    # Step 1: RxNorm search + approximateTerm fallback
    try:
        q = urllib.parse.urlencode({"name": name, "search": "2"})
        data = http_get_json(f"{RXNAV_BASE}/rxcui.json?{q}")
        ids = (data.get("idGroup") or {}).get("rxnormId") or []
        if ids:
            rxcui = str(ids[0])
        else:
            aq = urllib.parse.urlencode({"term": name, "maxEntries": "3"})
            approx = http_get_json(f"{RXNAV_BASE}/approximateTerm.json?{aq}")
            cands = (approx.get("approximateGroup") or {}).get("candidate") or []
            if cands:
                rxcui = str(cands[0].get("rxcui", ""))
    except Exception:
        rxcui = ""

    ingredients: list[str] = []
    brand_names: list[str] = []
    classes: list[dict] = []

    if rxcui:
        try:
            props = (http_get_json(f"{RXNAV_BASE}/rxcui/{rxcui}/properties.json").get("properties")) or {}
            canonical_name = props.get("name") or canonical_name
            tty = props.get("tty") or ""
            if tty in ("IN", "PIN", "MIN") and canonical_name:
                ingredients.append(canonical_name.lower())
        except Exception:
            pass

        try:
            rel = http_get_json(f"{RXNAV_BASE}/rxcui/{rxcui}/related.json?tty=IN+BN")
            for grp in (rel.get("relatedGroup") or {}).get("conceptGroup") or []:
                gtty = grp.get("tty", "")
                for cp in grp.get("conceptProperties") or []:
                    cname = (cp.get("name") or "").strip()
                    if not cname:
                        continue
                    if gtty == "IN" and tty != "IN" and cname.lower() not in ingredients:
                        ingredients.append(cname.lower())
                    elif gtty == "BN" and cname.lower() not in brand_names:
                        brand_names.append(cname.lower())
        except Exception:
            pass

        try:
            cq = urllib.parse.urlencode({"rxcui": rxcui})
            cdata = http_get_json(f"{RXNAV_BASE}/rxclass/class/byRxcui.json?{cq}")
            seen_cls = set()
            for entry in (cdata.get("rxclassDrugInfoList") or {}).get("rxclassDrugInfo") or []:
                item = entry.get("rxclassMinConceptItem") or {}
                cid = item.get("classId", "")
                cname = item.get("className", "")
                ctype = item.get("classType", "")
                if not cid or (cid, ctype) in seen_cls:
                    continue
                seen_cls.add((cid, ctype))
                if ctype.upper() in ("EPC", "MOA", "VA", "PE") or ctype.upper().startswith("ATC"):
                    classes.append(
                        {
                            "class_id": cid,
                            "class_name": cname,
                            "class_type": ctype,
                        }
                    )
        except Exception:
            pass

    if not ingredients:
        ingredients.append(name.lower())

    return {
        "input": name,
        "rxcui": rxcui,
        "canonical_name": canonical_name,
        "tty": tty,
        "active_ingredients": ingredients,
        "brand_names": brand_names[:8],
        "classes": classes,
    }


def fetch_openfda_label(profile: dict, api_key: str) -> dict:
    search_candidates = []
    for ing in profile["active_ingredients"]:
        safe = ing.replace('"', "")
        search_candidates.append(f'openfda.generic_name:"{safe}"')
        search_candidates.append(f'openfda.substance_name:"{safe}"')
    safe_input = profile["input"].replace('"', "")
    search_candidates.append(f'openfda.brand_name:"{safe_input}"')
    search_candidates.append(f'openfda.generic_name:"{safe_input}"')

    for query in search_candidates:
        params = {"search": query, "limit": "1"}
        if api_key:
            params["api_key"] = api_key
        url = f"{OPENFDA_LABEL_URL}?{urllib.parse.urlencode(params)}"
        try:
            data = http_get_json(url)
            results = data.get("results") or []
            if results:
                doc = results[0]
                set_id = doc.get("set_id") or ((doc.get("openfda") or {}).get("spl_set_id") or [""])[0]
                return {
                    "found": True,
                    "set_id": set_id,
                    "dailymed_url": f"{DAILYMED_WEB}{set_id}" if set_id else "",
                    "drug_interactions": " ".join(doc.get("drug_interactions") or []),
                    "contraindications": " ".join(doc.get("contraindications") or []),
                    "boxed_warning": " ".join(doc.get("boxed_warning") or []),
                    "warnings": " ".join(
                        (doc.get("warnings_and_cautions") or []) + (doc.get("warnings") or [])
                    ),
                }
        except urllib.error.HTTPError as he:
            if he.code == 404:
                continue
        except Exception:
            continue

    return {
        "found": False,
        "set_id": "",
        "dailymed_url": "",
        "drug_interactions": "",
        "contraindications": "",
        "boxed_warning": "",
        "warnings": "",
    }


def build_match_terms(profile: dict) -> list[tuple[str, str]]:
    """Return list of (term, match_source) tuples for searching another drug's FDA label."""
    terms: dict[str, str] = {}
    for ing in profile["active_ingredients"]:
        if len(ing) >= 3:
            terms[ing] = "ingredient"
            # Also split salt forms e.g. "warfarin sodium" -> "warfarin"
            first_word = ing.split()[0]
            if len(first_word) >= 4:
                terms.setdefault(first_word, "ingredient_base")

    inp = profile["input"].lower().strip()
    if len(inp) >= 3:
        terms.setdefault(inp, "input_name")

    for cls in profile["classes"]:
        cname_l = cls["class_name"].lower()
        for key, syns in CLASS_LABEL_SYNONYMS.items():
            if key in cname_l:
                for s in syns:
                    terms.setdefault(s, f"class:{cls['class_name']}")
        if cls["class_type"].upper() == "EPC":
            # Clean trailing [EPC] suffix if present
            cleaned = re.sub(r"\s*\[.*?\]\s*", "", cname_l).strip()
            if 5 <= len(cleaned) <= 45:
                terms.setdefault(cleaned, f"epc:{cls['class_name']}")

    return list(terms.items())


def extract_excerpt(text: str, start: int, end: int, window: int = 160) -> str:
    left = max(0, start - window)
    right = min(len(text), end + window)
    snippet = re.sub(r"\s+", " ", text[left:right]).strip()
    if left > 0:
        snippet = "..." + snippet
    if right < len(text):
        snippet = snippet + "..."
    return snippet


def classify_severity(section_name: str, excerpt: str) -> str:
    low = excerpt.lower()
    if section_name in ("boxed_warning", "contraindications"):
        return "HIGH"
    for cue in HIGH_SEVERITY_CUES:
        if cue in low:
            return "HIGH"
    for cue in MODERATE_SEVERITY_CUES:
        if cue in low:
            return "MODERATE"
    return "INFORMATIONAL"


def find_duplicate_classes(profiles: list[dict]) -> list[dict]:
    alerts = []

    # 1. Exact duplicate active ingredients
    ing_map: dict[str, list[str]] = {}
    for p in profiles:
        for ing in p["active_ingredients"]:
            ing_map.setdefault(ing, []).append(p["input"])
    for ing, drugs in ing_map.items():
        if len(set(drugs)) > 1:
            alerts.append(
                {
                    "type": "DUPLICATE_ACTIVE_INGREDIENT",
                    "class_type": "INGREDIENT",
                    "class_name": ing,
                    "drugs": sorted(set(drugs)),
                    "severity": "HIGH",
                    "note": f"Multiple medications share the identical active ingredient '{ing}'.",
                }
            )

    # 2. Overlapping EPC, VA, or ATC classes
    class_map: dict[tuple[str, str], dict] = {}
    for p in profiles:
        for cls in p["classes"]:
            ctype = cls["class_type"].upper()
            if ctype not in ("EPC", "VA") and not ctype.startswith("ATC"):
                continue
            # Filter out very broad 1-character ATC level 1 codes if longer codes exist
            if ctype.startswith("ATC") and len(cls["class_id"]) <= 1:
                continue
            key = (ctype, cls["class_name"])
            class_map.setdefault(
                key,
                {
                    "class_id": cls["class_id"],
                    "class_type": cls["class_type"],
                    "class_name": cls["class_name"],
                    "drugs": set(),
                },
            )
            class_map[key]["drugs"].add(p["input"])

    for (_, _), info in class_map.items():
        if len(info["drugs"]) > 1:
            alerts.append(
                {
                    "type": "DUPLICATE_THERAPEUTIC_CLASS",
                    "class_type": info["class_type"],
                    "class_id": info["class_id"],
                    "class_name": info["class_name"],
                    "drugs": sorted(info["drugs"]),
                    "severity": "MODERATE",
                    "note": f"Medications share therapeutic class '{info['class_name']}' ({info['class_type']}). Verify whether dual therapy is intentional.",
                }
            )

    return alerts


def cmd_check(args):
    raw_drugs = [d.strip() for d in args.drugs.split(",") if d.strip()]
    if len(raw_drugs) < 2:
        print(json.dumps({"error": "Provide at least 2 comma-separated drug names for --drugs (e.g. 'warfarin,aspirin')."}))
        sys.exit(1)

    api_key = load_nadia_property("nadia.prop.openfda.apiKey", "FDA_API_KEY")
    try:
        profiles = [resolve_drug_profile(d) for d in raw_drugs]
        labels = {p["input"]: fetch_openfda_label(p, api_key) for p in profiles}
        duplicate_alerts = find_duplicate_classes(profiles)

        interactions = []
        for i, drug_a in enumerate(profiles):
            label_a = labels[drug_a["input"]]
            if not label_a["found"]:
                continue
            sections_to_scan = [
                ("boxed_warning", label_a["boxed_warning"]),
                ("contraindications", label_a["contraindications"]),
                ("drug_interactions", label_a["drug_interactions"]),
            ]

            for j, drug_b in enumerate(profiles):
                if i == j:
                    continue
                terms_b = build_match_terms(drug_b)
                pair_hits = []
                seen_excerpts = set()

                for sec_name, sec_text in sections_to_scan:
                    if not sec_text:
                        continue
                    for term, source in terms_b:
                        pattern = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE)
                        match = pattern.search(sec_text)
                        if match:
                            excerpt = extract_excerpt(sec_text, match.start(), match.end())
                            if excerpt in seen_excerpts:
                                continue
                            seen_excerpts.add(excerpt)
                            severity = classify_severity(sec_name, excerpt)
                            pair_hits.append(
                                {
                                    "section": sec_name,
                                    "matched_term": term,
                                    "match_basis": source,
                                    "severity_cue": severity,
                                    "excerpt": excerpt,
                                }
                            )
                            if len(pair_hits) >= 4:
                                break

                if pair_hits:
                    sev_rank = {"HIGH": 3, "MODERATE": 2, "INFORMATIONAL": 1}
                    top_sev = max(pair_hits, key=lambda h: sev_rank.get(h["severity_cue"], 0))["severity_cue"]
                    interactions.append(
                        {
                            "source_label_drug": drug_a["input"],
                            "interacting_drug": drug_b["input"],
                            "highest_severity_cue": top_sev,
                            "source_set_id": label_a["set_id"],
                            "source_url": label_a["dailymed_url"],
                            "matches": pair_hits,
                        }
                    )

        print(
            json.dumps(
                {
                    "drugs_checked": raw_drugs,
                    "method": "NLM RxNorm + RxClass + openFDA SPL Label Cross-Screening (legacy NLM RxNav Interaction API discontinued)",
                    "drugs_resolved": [
                        {
                            "input": p["input"],
                            "rxcui": p["rxcui"],
                            "canonical_name": p["canonical_name"],
                            "active_ingredients": p["active_ingredients"],
                            "epc_classes": [c["class_name"] for c in p["classes"] if c["class_type"].upper() == "EPC"],
                            "fda_label_found": labels[p["input"]]["found"],
                            "dailymed_url": labels[p["input"]]["dailymed_url"],
                        }
                        for p in profiles
                    ],
                    "duplicate_therapy_alerts": duplicate_alerts,
                    "potential_interactions_count": len(interactions),
                    "potential_interactions": interactions,
                    "disclaimer": "Informational screening from FDA drug labels and NLM RxClass only; absence of a text match does not rule out a clinical interaction. Consult a licensed pharmacist or physician.",
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Drug interaction screening failed: {exc}"}))
        sys.exit(1)


def cmd_duplicate_therapy(args):
    raw_drugs = [d.strip() for d in args.drugs.split(",") if d.strip()]
    if len(raw_drugs) < 2:
        print(json.dumps({"error": "Provide at least 2 comma-separated drug names for --drugs."}))
        sys.exit(1)
    try:
        profiles = [resolve_drug_profile(d) for d in raw_drugs]
        alerts = find_duplicate_classes(profiles)
        print(
            json.dumps(
                {
                    "drugs_checked": raw_drugs,
                    "resolved": [
                        {
                            "input": p["input"],
                            "rxcui": p["rxcui"],
                            "canonical_name": p["canonical_name"],
                            "active_ingredients": p["active_ingredients"],
                            "classes": p["classes"],
                        }
                        for p in profiles
                    ],
                    "duplicate_count": len(alerts),
                    "duplicates": alerts,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Duplicate therapy check failed: {exc}"}))
        sys.exit(1)


def cmd_allergy_screen(args):
    allergies = [a.strip().lower() for a in args.allergies.split(",") if a.strip()]
    if not allergies:
        print(json.dumps({"error": "Provide one or more comma-separated allergens via --allergies."}))
        sys.exit(1)

    api_key = load_nadia_property("nadia.prop.openfda.apiKey", "FDA_API_KEY")
    try:
        profile = resolve_drug_profile(args.drug)
        label = fetch_openfda_label(profile, api_key)

        findings = []
        class_text = " | ".join(
            [c["class_name"] for c in profile["classes"]] + profile["active_ingredients"] + [profile["canonical_name"]]
        )
        label_sections = [
            ("boxed_warning", label["boxed_warning"]),
            ("contraindications", label["contraindications"]),
            ("warnings", label["warnings"]),
        ]

        for allergen in allergies:
            keywords = {allergen}
            for known_key, related in ALLERGY_CROSS_REACTIVITY.items():
                if allergen == known_key or allergen in known_key or known_key in allergen:
                    keywords.update(related)

            class_hits = []
            for kw in sorted(keywords):
                if re.search(r"\b" + re.escape(kw) + r"\b", class_text, re.IGNORECASE):
                    class_hits.append(kw)

            label_hits = []
            for sec_name, sec_text in label_sections:
                if not sec_text:
                    continue
                for kw in sorted(keywords):
                    m = re.search(r"\b" + re.escape(kw) + r"\b", sec_text, re.IGNORECASE)
                    if m:
                        label_hits.append(
                            {
                                "section": sec_name,
                                "keyword": kw,
                                "excerpt": extract_excerpt(sec_text, m.start(), m.end(), window=150),
                            }
                        )
                        if len(label_hits) >= 4:
                            break

            risk_level = "NONE_DETECTED"
            if class_hits and label_hits:
                risk_level = "HIGH"
            elif class_hits or any(h["section"] in ("contraindications", "boxed_warning") for h in label_hits):
                risk_level = "HIGH"
            elif label_hits:
                risk_level = "MODERATE"

            findings.append(
                {
                    "allergen": allergen,
                    "risk_flag": risk_level,
                    "keywords_checked": sorted(keywords),
                    "ingredient_or_class_matches": class_hits,
                    "fda_label_matches": label_hits,
                }
            )

        print(
            json.dumps(
                {
                    "drug": profile["input"],
                    "rxcui": profile["rxcui"],
                    "canonical_name": profile["canonical_name"],
                    "active_ingredients": profile["active_ingredients"],
                    "epc_classes": [c["class_name"] for c in profile["classes"] if c["class_type"].upper() == "EPC"],
                    "dailymed_url": label["dailymed_url"],
                    "allergies_screened": allergies,
                    "findings": findings,
                    "disclaimer": "Informational cross-reactivity screening only. Always verify drug allergies and cross-sensitivity with a licensed pharmacist or physician.",
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Allergy cross-reactivity screening failed: {exc}"}))
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Screen medication pairs for FDA label interactions, duplicate therapy classes, and allergy cross-reactivity."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Multi-layer interaction and duplicate-therapy check across 2+ medications")
    p_check.add_argument(
        "--drugs",
        required=True,
        help="Comma-separated list of medications (e.g. 'warfarin,aspirin,lisinopril')",
    )
    p_check.set_defaults(func=cmd_check)

    p_dup = sub.add_parser("duplicate-therapy", help="Compare EPC/ATC/VA therapeutic classes via RxClass to flag overlap")
    p_dup.add_argument(
        "--drugs",
        required=True,
        help="Comma-separated list of medications (e.g. 'ibuprofen,naproxen,lisinopril')",
    )
    p_dup.set_defaults(func=cmd_duplicate_therapy)

    p_allergy = sub.add_parser("allergy-screen", help="Screen a medication against reported patient allergies")
    p_allergy.add_argument("--drug", required=True, help="Medication to screen (e.g. amoxicillin, celecoxib)")
    p_allergy.add_argument(
        "--allergies",
        required=True,
        help="Comma-separated allergy list (e.g. 'penicillin,sulfa')",
    )
    p_allergy.set_defaults(func=cmd_allergy_screen)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
