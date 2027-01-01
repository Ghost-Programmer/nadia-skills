#!/usr/bin/env python3
"""
NLM RxNorm & RxClass REST API CLI for Nadia.
Provides keyless lookup of canonical RxCUI identifiers, active ingredients,
brand/generic relationships, NDC mappings, and ATC/EPC/MoA/PE/VA drug classes.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

RXNAV_BASE = "https://rxnav.nlm.nih.gov/REST"
USER_AGENT = "Nadia-Agent-RxNormLookup/1.0"


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_rxcui_properties(rxcui: str) -> dict:
    url = f"{RXNAV_BASE}/rxcui/{urllib.parse.quote(str(rxcui))}/properties.json"
    try:
        data = http_get_json(url)
        return data.get("properties") or {}
    except Exception:
        return {}


def resolve_name_to_rxcuis(name: str, limit: int = 5) -> tuple[str, list[dict]]:
    q = urllib.parse.urlencode({"name": name, "search": "2"})
    data = http_get_json(f"{RXNAV_BASE}/rxcui.json?{q}")
    ids = (data.get("idGroup") or {}).get("rxnormId") or []

    if ids:
        results = []
        for rxcui in ids[:limit]:
            props = fetch_rxcui_properties(rxcui)
            results.append(
                {
                    "rxcui": str(rxcui),
                    "name": props.get("name", ""),
                    "tty": props.get("tty", ""),
                    "synonym": props.get("synonym", ""),
                    "umlscui": props.get("umlscui", ""),
                }
            )
        return "exact_or_normalized", results

    approx_q = urllib.parse.urlencode({"term": name, "maxEntries": str(max(limit, 5))})
    approx = http_get_json(f"{RXNAV_BASE}/approximateTerm.json?{approx_q}")
    candidates = (approx.get("approximateGroup") or {}).get("candidate") or []
    seen = set()
    results = []
    for cand in candidates:
        rxcui = str(cand.get("rxcui", "")).strip()
        if not rxcui or rxcui in seen:
            continue
        seen.add(rxcui)
        props = fetch_rxcui_properties(rxcui)
        results.append(
            {
                "rxcui": rxcui,
                "name": props.get("name") or cand.get("name", ""),
                "tty": props.get("tty", ""),
                "synonym": props.get("synonym", ""),
                "score": cand.get("score"),
                "rank": cand.get("rank"),
            }
        )
        if len(results) >= limit:
            break
    return "approximate", results


def cmd_search(args):
    try:
        match_type, results = resolve_name_to_rxcuis(args.name, limit=args.limit)
        print(
            json.dumps(
                {
                    "query": args.name,
                    "match_type": match_type,
                    "count": len(results),
                    "results": results,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"RxNorm search failed: {exc}"}))
        sys.exit(1)


def cmd_details(args):
    rxcui = str(args.rxcui).strip()
    try:
        all_props_url = f"{RXNAV_BASE}/rxcui/{urllib.parse.quote(rxcui)}/allProperties.json?prop=all"
        related_url = f"{RXNAV_BASE}/rxcui/{urllib.parse.quote(rxcui)}/related.json?tty=IN+BN+SCD+SBD"

        all_props_data = http_get_json(all_props_url)
        related_data = http_get_json(related_url)

        prop_concepts = (all_props_data.get("propConceptGroup") or {}).get("propConcept") or []
        properties_by_name: dict[str, list[str]] = {}
        for item in prop_concepts:
            pname = item.get("propName", "UNKNOWN")
            pval = item.get("propValue", "")
            if pval:
                properties_by_name.setdefault(pname, [])
                if pval not in properties_by_name[pname]:
                    properties_by_name[pname].append(pval)

        related_groups = (related_data.get("relatedGroup") or {}).get("conceptGroup") or []
        related_map = {
            "ingredients": [],
            "brand_names": [],
            "clinical_drugs": [],
            "branded_drugs": [],
        }
        tty_bucket = {
            "IN": "ingredients",
            "BN": "brand_names",
            "SCD": "clinical_drugs",
            "SBD": "branded_drugs",
        }
        for grp in related_groups:
            tty = grp.get("tty", "")
            bucket = tty_bucket.get(tty)
            if not bucket:
                continue
            for cp in grp.get("conceptProperties") or []:
                related_map[bucket].append(
                    {
                        "rxcui": cp.get("rxcui"),
                        "name": cp.get("name"),
                        "tty": cp.get("tty"),
                        "synonym": cp.get("synonym", ""),
                    }
                )

        canonical_name = (properties_by_name.get("RxNorm Name") or [""])[0]
        tty_val = (properties_by_name.get("TTY") or [""])[0]

        print(
            json.dumps(
                {
                    "rxcui": rxcui,
                    "name": canonical_name,
                    "tty": tty_val,
                    "properties": properties_by_name,
                    "related": related_map,
                    "counts": {k: len(v) for k, v in related_map.items()},
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"RxNorm details lookup failed for RxCUI {rxcui}: {exc}"}))
        sys.exit(1)


def cmd_ndc(args):
    if not args.rxcui and not args.ndc:
        print(json.dumps({"error": "Provide either --rxcui or --ndc."}))
        sys.exit(1)

    try:
        if args.ndc:
            ndc_clean = args.ndc.strip()
            q = urllib.parse.urlencode({"ndc": ndc_clean})
            data = http_get_json(f"{RXNAV_BASE}/ndcstatus.json?{q}")
            status = data.get("ndcStatus") or {}
            print(
                json.dumps(
                    {
                        "query_ndc": ndc_clean,
                        "status": status.get("status"),
                        "rxcui": status.get("rxcui"),
                        "concept_name": status.get("conceptName"),
                        "concept_status": status.get("conceptStatus"),
                        "ndc11": status.get("ndc11"),
                        "comment": status.get("comment"),
                        "sources": (status.get("sourceList") or {}).get("sourceName") or [],
                        "ndc_history": status.get("ndcHistory") or [],
                    },
                    indent=2,
                )
            )
            return

        rxcui = str(args.rxcui).strip()
        data = http_get_json(f"{RXNAV_BASE}/rxcui/{urllib.parse.quote(rxcui)}/ndcs.json")
        ndcs = ((data.get("ndcGroup") or {}).get("ndcList") or {}).get("ndc") or []
        props = fetch_rxcui_properties(rxcui)
        print(
            json.dumps(
                {
                    "rxcui": rxcui,
                    "name": props.get("name", ""),
                    "tty": props.get("tty", ""),
                    "count": len(ndcs),
                    "ndcs": ndcs[: args.limit] if args.limit > 0 else ndcs,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"RxNorm NDC lookup failed: {exc}"}))
        sys.exit(1)


def cmd_classes(args):
    if not args.rxcui and not args.name:
        print(json.dumps({"error": "Provide either --rxcui or --name."}))
        sys.exit(1)

    try:
        rxcui = str(args.rxcui).strip() if args.rxcui else ""
        drug_name = args.name or ""

        if not rxcui:
            _, matches = resolve_name_to_rxcuis(args.name, limit=1)
            if not matches:
                print(json.dumps({"error": f"Could not resolve drug name '{args.name}' to an RxCUI."}))
                sys.exit(1)
            rxcui = matches[0]["rxcui"]
            drug_name = matches[0].get("name") or args.name
        else:
            props = fetch_rxcui_properties(rxcui)
            drug_name = props.get("name", drug_name)

        q = urllib.parse.urlencode({"rxcui": rxcui})
        data = http_get_json(f"{RXNAV_BASE}/rxclass/class/byRxcui.json?{q}")
        entries = (data.get("rxclassDrugInfoList") or {}).get("rxclassDrugInfo") or []

        seen = set()
        classes = []
        by_type = {
            "ATC": [],
            "EPC": [],
            "MoA": [],
            "PE": [],
            "VA": [],
            "OTHER": [],
        }

        for entry in entries:
            item = entry.get("rxclassMinConceptItem") or {}
            cid = item.get("classId", "")
            cname = item.get("className", "")
            ctype = item.get("classType", "")
            rela = entry.get("rela", "")
            rela_source = entry.get("relaSource", "")

            dedup_key = (cid, cname, ctype, rela)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)

            record = {
                "class_id": cid,
                "class_name": cname,
                "class_type": ctype,
                "relation": rela,
                "source": rela_source,
            }
            classes.append(record)

            ctype_upper = ctype.upper()
            if ctype_upper.startswith("ATC"):
                by_type["ATC"].append(record)
            elif ctype_upper == "EPC":
                by_type["EPC"].append(record)
            elif ctype_upper == "MOA":
                by_type["MoA"].append(record)
            elif ctype_upper == "PE":
                by_type["PE"].append(record)
            elif ctype_upper == "VA":
                by_type["VA"].append(record)
            else:
                by_type["OTHER"].append(record)

        print(
            json.dumps(
                {
                    "rxcui": rxcui,
                    "drug_name": drug_name,
                    "count": len(classes),
                    "classes_by_type": by_type,
                    "classes": classes,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"RxClass lookup failed: {exc}"}))
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Query NLM RxNorm and RxClass REST APIs for drug normalization, NDCs, and therapeutic classes."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Resolve a drug name to canonical RxCUI, name, and term type (TTY)")
    p_search.add_argument("--name", required=True, help="Medication name (generic or brand, e.g. lisinopril, Lipitor)")
    p_search.add_argument("--limit", type=int, default=5, help="Max candidate matches to return (default: 5)")
    p_search.set_defaults(func=cmd_search)

    p_details = sub.add_parser("details", help="Fetch full RxNorm properties and related ingredients/brands/generics")
    p_details.add_argument("--rxcui", required=True, help="Canonical RxNorm Concept Unique Identifier (RxCUI)")
    p_details.set_defaults(func=cmd_details)

    p_ndc = sub.add_parser("ndc", help="Map an RxCUI to NDC codes or look up an NDC status")
    p_ndc.add_argument("--rxcui", default="", help="RxCUI to list associated NDC codes")
    p_ndc.add_argument("--ndc", default="", help="10-digit or 11-digit NDC code to resolve")
    p_ndc.add_argument("--limit", type=int, default=50, help="Max NDCs to return when querying by --rxcui (0=all)")
    p_ndc.set_defaults(func=cmd_ndc)

    p_classes = sub.add_parser("classes", help="Fetch ATC, EPC, MoA, PE, and VA therapeutic classes via RxClass")
    p_classes.add_argument("--rxcui", default="", help="RxCUI to classify")
    p_classes.add_argument("--name", default="", help="Drug name (resolved automatically to RxCUI if --rxcui omitted)")
    p_classes.set_defaults(func=cmd_classes)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
