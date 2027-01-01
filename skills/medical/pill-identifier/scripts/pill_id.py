#!/usr/bin/env python3
"""
Pill Imprint & National Drug Code (NDC) Identification CLI for Nadia.
Uses openFDA Drug Labeling / NDC Directory APIs, NLM DailyMed SPL search,
and NLM RxNorm NDC Status API. Optionally reads nadia.prop.openfda.apiKey
from ~/.nadia/nadia.properties (or FDA_API_KEY).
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

OPENFDA_LABEL_URL = "https://api.fda.gov/drug/label.json"
OPENFDA_NDC_URL = "https://api.fda.gov/drug/ndc.json"
DAILYMED_BASE = "https://dailymed.nlm.nih.gov/dailymed/services/v2"
DAILYMED_WEB = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid="
RXNAV_BASE = "https://rxnav.nlm.nih.gov/REST"
USER_AGENT = "Nadia-Agent-PillIdentifier/1.0"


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


def query_openfda(base_url: str, search_expr: str, limit: int, api_key: str) -> list[dict]:
    params = {"search": search_expr, "limit": str(limit)}
    if api_key:
        params["api_key"] = api_key
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        return data.get("results") or []
    except urllib.error.HTTPError as he:
        if he.code == 404:
            return []
        raise


def clean_term(val: str) -> str:
    return val.replace('"', "").strip()


def cmd_imprint(args):
    imprint = clean_term(args.imprint)
    color = clean_term(args.color)
    shape = clean_term(args.shape)

    if not imprint and not color and not shape:
        print(json.dumps({"error": "Provide at least --imprint (recommended), --color, or --shape."}))
        sys.exit(1)

    api_key = load_nadia_property("nadia.prop.openfda.apiKey", "FDA_API_KEY")

    # Build tiered openFDA spl_product_data_elements queries from most specific to broader
    clauses = []
    if imprint:
        clauses.append(f'spl_product_data_elements:"{imprint}"')
    if color:
        clauses.append(f'spl_product_data_elements:"{color}"')
    if shape:
        clauses.append(f'spl_product_data_elements:"{shape}"')

    query_tiers = []
    if clauses:
        query_tiers.append(("exact_combined", " AND ".join(clauses)))
    if imprint and color and shape:
        query_tiers.append(("imprint_and_color", f'spl_product_data_elements:"{imprint}" AND spl_product_data_elements:"{color}"'))
    if imprint and (color or shape):
        query_tiers.append(("imprint_only", f'spl_product_data_elements:"{imprint}"'))
    if imprint and " " in imprint:
        tokens = [t for t in re.split(r"[\s;/\-]+", imprint) if t]
        if len(tokens) > 1:
            tok_expr = " AND ".join(f'spl_product_data_elements:"{t}"' for t in tokens)
            query_tiers.append(("imprint_tokens", tok_expr))

    try:
        docs = []
        matched_tier = ""
        for tier_name, expr in query_tiers:
            docs = query_openfda(OPENFDA_LABEL_URL, expr, limit=args.limit, api_key=api_key)
            if docs:
                matched_tier = tier_name
                break

        candidates = []
        seen_setids = set()
        for doc in docs:
            openfda = doc.get("openfda") or {}
            set_id = doc.get("set_id") or (openfda.get("spl_set_id") or [""])[0]
            if set_id and set_id in seen_setids:
                continue
            if set_id:
                seen_setids.add(set_id)

            spl_elem = " ".join(doc.get("spl_product_data_elements") or [])
            how_supplied = " ".join(doc.get("how_supplied") or [])
            desc_text = " ".join(doc.get("description") or [])

            candidates.append(
                {
                    "brand_name": (openfda.get("brand_name") or [""])[0],
                    "generic_name": (openfda.get("generic_name") or [""])[0],
                    "substance_name": openfda.get("substance_name") or [],
                    "route": openfda.get("route") or [],
                    "manufacturer": (openfda.get("manufacturer_name") or [""])[0],
                    "product_ndc": openfda.get("product_ndc") or [],
                    "rxcui": (openfda.get("rxcui") or [])[:5],
                    "set_id": set_id,
                    "dailymed_url": f"{DAILYMED_WEB}{set_id}" if set_id else "",
                    "spl_product_data_elements": spl_elem[:450],
                    "appearance_excerpt": (how_supplied or desc_text)[:350],
                }
            )

        # Enrich with DailyMed SPL search if we found few/no candidates and an imprint or drug term exists
        dailymed_fallback = []
        if not candidates and imprint:
            try:
                dm_params = urllib.parse.urlencode({"drug_name": imprint, "pagesize": str(min(args.limit, 5))})
                dm_data = http_get_json(f"{DAILYMED_BASE}/spls.json?{dm_params}")
                for item in dm_data.get("data") or []:
                    sid = item.get("setid", "")
                    dailymed_fallback.append(
                        {
                            "set_id": sid,
                            "title": item.get("title", ""),
                            "published_date": item.get("published_date", ""),
                            "dailymed_url": f"{DAILYMED_WEB}{sid}" if sid else "",
                        }
                    )
            except Exception:
                pass

        print(
            json.dumps(
                {
                    "query": {
                        "imprint": imprint or None,
                        "color": color or None,
                        "shape": shape or None,
                    },
                    "match_tier": matched_tier or ("dailymed_fallback" if dailymed_fallback else "none"),
                    "count": len(candidates),
                    "candidates": candidates,
                    "dailymed_fallback": dailymed_fallback,
                    "safety_note": "Visual pill identification from imprint/color/shape must be confirmed against official DailyMed pill imagery or by a licensed pharmacist before ingestion.",
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Pill imprint lookup failed: {exc}"}))
        sys.exit(1)


def normalize_ndc_variants(ndc_raw: str) -> dict:
    cleaned = ndc_raw.strip()
    digits = re.sub(r"\D", "", cleaned)
    parts = [p for p in cleaned.split("-") if p]

    product_ndc_candidates = []
    package_ndc_candidates = [cleaned]

    if len(parts) == 3:
        product_ndc_candidates.append(f"{parts[0]}-{parts[1]}")
        # Also convert 11-digit 5-4-2 to possible 10-digit FDA formats if leading zeros present
        if len(parts[0]) == 5 and parts[0].startswith("0"):
            product_ndc_candidates.append(f"{parts[0][1:]}-{parts[1]}")
            package_ndc_candidates.append(f"{parts[0][1:]}-{parts[1]}-{parts[2]}")
        if len(parts[1]) == 4 and parts[1].startswith("0"):
            product_ndc_candidates.append(f"{parts[0]}-{parts[1][1:]}")
            package_ndc_candidates.append(f"{parts[0]}-{parts[1][1:]}-{parts[2]}")
        if len(parts[2]) == 2 and parts[2].startswith("0"):
            package_ndc_candidates.append(f"{parts[0]}-{parts[1]}-{parts[2][1:]}")
    elif len(parts) == 2:
        product_ndc_candidates.append(cleaned)
    elif len(digits) == 11:
        # Standard 11-digit HIPAA NDC is 5-4-2; try 5-4-2 and 10-digit FDA variants (4-4-2, 5-3-2, 5-4-1)
        p5, p4, p2 = digits[:5], digits[5:9], digits[9:11]
        package_ndc_candidates.append(f"{p5}-{p4}-{p2}")
        product_ndc_candidates.append(f"{p5}-{p4}")
        if p5.startswith("0"):
            product_ndc_candidates.append(f"{p5[1:]}-{p4}")
            package_ndc_candidates.append(f"{p5[1:]}-{p4}-{p2}")
        if p4.startswith("0"):
            product_ndc_candidates.append(f"{p5}-{p4[1:]}")
            package_ndc_candidates.append(f"{p5}-{p4[1:]}-{p2}")
        if p2.startswith("0"):
            package_ndc_candidates.append(f"{p5}-{p4}-{p2[1:]}")
    elif len(digits) == 10:
        # Could be 4-4-2, 5-3-2, or 5-4-1
        product_ndc_candidates.extend([f"{digits[:4]}-{digits[4:8]}", f"{digits[:5]}-{digits[5:8]}", f"{digits[:5]}-{digits[5:9]}"])
        package_ndc_candidates.extend(
            [
                f"{digits[:4]}-{digits[4:8]}-{digits[8:]}",
                f"{digits[:5]}-{digits[5:8]}-{digits[8:]}",
                f"{digits[:5]}-{digits[5:9]}-{digits[9:]}",
            ]
        )

    return {
        "raw": cleaned,
        "digits": digits,
        "product_candidates": list(dict.fromkeys(product_ndc_candidates)),
        "package_candidates": list(dict.fromkeys(package_ndc_candidates)),
    }


def cmd_ndc(args):
    ndc_raw = args.ndc.strip()
    api_key = load_nadia_property("nadia.prop.openfda.apiKey", "FDA_API_KEY")
    variants = normalize_ndc_variants(ndc_raw)

    try:
        # 1. Query NLM RxNorm /ndcstatus.json
        rxnorm_status = {}
        try:
            q = urllib.parse.urlencode({"ndc": ndc_raw})
            rdata = http_get_json(f"{RXNAV_BASE}/ndcstatus.json?{q}")
            st = rdata.get("ndcStatus") or {}
            rxnorm_status = {
                "status": st.get("status"),
                "rxcui": st.get("rxcui"),
                "concept_name": st.get("conceptName"),
                "concept_status": st.get("conceptStatus"),
                "ndc11": st.get("ndc11"),
                "comment": st.get("comment"),
            }
        except Exception:
            rxnorm_status = {}

        # 2. Query openFDA /drug/ndc.json across package & product NDC variants
        fda_records = []
        for pkg in variants["package_candidates"]:
            fda_records = query_openfda(OPENFDA_NDC_URL, f'packaging.package_ndc:"{pkg}"', limit=5, api_key=api_key)
            if fda_records:
                break
        if not fda_records:
            for prod in variants["product_candidates"]:
                fda_records = query_openfda(OPENFDA_NDC_URL, f'product_ndc:"{prod}"', limit=5, api_key=api_key)
                if fda_records:
                    break

        products = []
        for rec in fda_records:
            openfda = rec.get("openfda") or {}
            set_id = (openfda.get("spl_set_id") or [""])[0]
            products.append(
                {
                    "product_ndc": rec.get("product_ndc"),
                    "brand_name": rec.get("brand_name"),
                    "generic_name": rec.get("generic_name"),
                    "labeler_name": rec.get("labeler_name"),
                    "dosage_form": rec.get("dosage_form"),
                    "route": rec.get("route") or [],
                    "product_type": rec.get("product_type"),
                    "marketing_category": rec.get("marketing_category"),
                    "application_number": rec.get("application_number"),
                    "active_ingredients": rec.get("active_ingredients") or [],
                    "pharm_class": rec.get("pharm_class") or [],
                    "packaging": rec.get("packaging") or [],
                    "spl_set_id": set_id,
                    "dailymed_url": f"{DAILYMED_WEB}{set_id}" if set_id else "",
                }
            )

        print(
            json.dumps(
                {
                    "query_ndc": ndc_raw,
                    "rxnorm_ndc_status": rxnorm_status,
                    "openfda_match_count": len(products),
                    "products": products,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"NDC resolution failed for '{ndc_raw}': {exc}"}))
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Identify solid dosage forms by pill imprint/color/shape or resolve 10/11-digit NDC codes."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_imp = sub.add_parser("imprint", help="Search openFDA SPL metadata and DailyMed by pill imprint, color, and shape")
    p_imp.add_argument("--imprint", default="", help="Pill imprint code (e.g. 'L484', 'M365', 'GG 258')")
    p_imp.add_argument("--color", default="", help="Optional pill color (e.g. WHITE, BLUE, PINK, YELLOW)")
    p_imp.add_argument("--shape", default="", help="Optional pill shape (e.g. OVAL, ROUND, CAPSULE, OBLONG)")
    p_imp.add_argument("--limit", type=int, default=10, help="Max candidate products to return (default: 10)")
    p_imp.set_defaults(func=cmd_imprint)

    p_ndc = sub.add_parser("ndc", help="Resolve a 10-digit or 11-digit National Drug Code (NDC)")
    p_ndc.add_argument("--ndc", required=True, help="NDC code (e.g. '0069-0154-01', '00069015401', or '0069-0154')")
    p_ndc.set_defaults(func=cmd_ndc)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
