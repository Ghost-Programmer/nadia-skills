#!/usr/bin/env python3
"""
Patient Drug Guide, Generic Equivalents & CMS NADAC Pricing CLI for Nadia.
Keyless integration with NLM MedlinePlus Connect, NLM RxNorm, and CMS Medicaid NADAC.
"""

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

RXNAV_BASE = "https://rxnav.nlm.nih.gov/REST"
MEDLINEPLUS_URL = "https://connect.medlineplus.gov/service"
MEDLINEPLUS_RXNORM_OID = "2.16.840.1.113883.6.88"
CMS_NADAC_DEFAULT_DATASET = "dfa2ab14-06c2-457a-9e36-5cb6d80f8d93"
CMS_DATASTORE_BASE = "https://data.medicaid.gov/api/1/datastore/query"
CMS_METASTORE_URL = "https://data.medicaid.gov/api/1/metastore/schemas/dataset/items"
USER_AGENT = "Nadia-Agent-PatientDrugGuide/1.0"


def http_get_json(url: str) -> dict | list:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_post_json(url: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def strip_html(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"<br\s*/?>", "\n", raw, flags=re.I)
    text = re.sub(r"</p\s*>", "\n\n", text, flags=re.I)
    text = re.sub(r"<li[^>]*>", "\n- ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def resolve_rxnorm(name: str) -> tuple[str, str, str]:
    q = urllib.parse.urlencode({"name": name, "search": "2"})
    data = http_get_json(f"{RXNAV_BASE}/rxcui.json?{q}")
    ids = (data.get("idGroup") or {}).get("rxnormId") or []
    rxcui = str(ids[0]) if ids else ""

    if not rxcui:
        aq = urllib.parse.urlencode({"term": name, "maxEntries": "3"})
        approx = http_get_json(f"{RXNAV_BASE}/approximateTerm.json?{aq}")
        cands = (approx.get("approximateGroup") or {}).get("candidate") or []
        if cands:
            rxcui = str(cands[0].get("rxcui", ""))

    if not rxcui:
        return "", name, ""

    props = (http_get_json(f"{RXNAV_BASE}/rxcui/{rxcui}/properties.json").get("properties")) or {}
    return rxcui, props.get("name") or name, props.get("tty") or ""


def query_medlineplus_by_rxcui(rxcui: str) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "mainSearchCriteria.v.cs": MEDLINEPLUS_RXNORM_OID,
            "mainSearchCriteria.v.c": str(rxcui),
            "knowledgeResponseType": "application/json",
        }
    )
    data = http_get_json(f"{MEDLINEPLUS_URL}?{params}")
    feed = data.get("feed") or {}
    entries = feed.get("entry") or []
    guides = []
    for entry in entries:
        title = (entry.get("title") or {}).get("_value", "")
        summary_raw = (entry.get("summary") or {}).get("_value", "")
        updated = (entry.get("updated") or {}).get("_value", "")
        entry_id = (entry.get("id") or {}).get("_value", "")
        links = entry.get("link") or []
        url = links[0].get("href", "") if links and isinstance(links[0], dict) else ""
        guides.append(
            {
                "title": title,
                "summary": strip_html(summary_raw),
                "url": url,
                "updated": updated,
                "id": entry_id,
            }
        )
    return guides


def cmd_guide(args):
    if not args.name and not args.rxcui:
        print(json.dumps({"error": "Provide either --name or --rxcui."}))
        sys.exit(1)

    try:
        rxcui = str(args.rxcui).strip() if args.rxcui else ""
        drug_name = args.name.strip() if args.name else ""
        tty = ""

        if not rxcui:
            rxcui, drug_name, tty = resolve_rxnorm(drug_name)
            if not rxcui:
                print(json.dumps({"error": f"Could not resolve '{args.name}' to an RxNorm RxCUI."}))
                sys.exit(1)
        else:
            try:
                props = (http_get_json(f"{RXNAV_BASE}/rxcui/{rxcui}/properties.json").get("properties")) or {}
                drug_name = props.get("name") or drug_name
                tty = props.get("tty") or ""
            except Exception:
                pass

        guides = query_medlineplus_by_rxcui(rxcui)
        resolved_via = rxcui

        # If direct RxCUI had no MedlinePlus monograph, try related IN / SCD / BN RxCUIs
        if not guides:
            try:
                rel = http_get_json(f"{RXNAV_BASE}/rxcui/{rxcui}/related.json?tty=IN+SCD+SBD")
                fallback_ids = []
                for grp in (rel.get("relatedGroup") or {}).get("conceptGroup") or []:
                    for cp in (grp.get("conceptProperties") or [])[:2]:
                        cid = str(cp.get("rxcui", "")).strip()
                        if cid and cid != rxcui and cid not in fallback_ids:
                            fallback_ids.append(cid)
                for fid in fallback_ids[:4]:
                    guides = query_medlineplus_by_rxcui(fid)
                    if guides:
                        resolved_via = fid
                        break
            except Exception:
                pass

        print(
            json.dumps(
                {
                    "query": {"name": args.name or None, "rxcui": args.rxcui or None},
                    "rxcui": rxcui,
                    "medlineplus_query_rxcui": resolved_via,
                    "drug_name": drug_name,
                    "tty": tty,
                    "source": "NLM MedlinePlus Connect",
                    "count": len(guides),
                    "guides": guides,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"MedlinePlus patient drug guide lookup failed: {exc}"}))
        sys.exit(1)


def discover_nadac_dataset_id() -> str:
    try:
        items = http_get_json(CMS_METASTORE_URL)
        if isinstance(items, list):
            # Prefer latest NADAC (National Average Drug Acquisition Cost) dataset by modified date
            nadac_items = [
                it
                for it in items
                if isinstance(it, dict)
                and "nadac" in (it.get("title") or "").lower()
                and "national average drug acquisition cost" in (it.get("title") or "").lower()
            ]
            nadac_items.sort(key=lambda x: x.get("modified") or "", reverse=True)
            for it in nadac_items:
                ident = it.get("identifier")
                if ident:
                    return str(ident)
    except Exception:
        pass
    return CMS_NADAC_DEFAULT_DATASET


def query_cms_nadac(dataset_id: str, name: str, ndc: str, limit: int) -> dict:
    conditions = []
    if ndc:
        ndc_digits = re.sub(r"\D", "", ndc)
        conditions.append({"property": "ndc", "value": ndc_digits or ndc.strip(), "operator": "="})
    if name:
        conditions.append({"property": "ndc_description", "value": f"%{name.strip().upper()}%", "operator": "like"})

    payload = {
        "conditions": conditions,
        "limit": limit,
        "offset": 0,
        "sorts": [{"property": "effective_date", "order": "desc"}],
    }
    url = f"{CMS_DATASTORE_BASE}/{dataset_id}/0"
    return http_post_json(url, payload)


def cmd_pricing(args):
    if not args.name and not args.ndc:
        print(json.dumps({"error": "Provide either --name or --ndc for NADAC pricing lookup."}))
        sys.exit(1)

    dataset_id = CMS_NADAC_DEFAULT_DATASET
    try:
        try:
            data = query_cms_nadac(dataset_id, args.name, args.ndc, args.limit)
        except urllib.error.HTTPError as he:
            if he.code in (400, 404):
                dataset_id = discover_nadac_dataset_id()
                data = query_cms_nadac(dataset_id, args.name, args.ndc, args.limit)
            else:
                raise

        rows = data.get("results") or []
        pricing_rows = []
        for r in rows:
            otc_flag = str(r.get("otc", "")).strip().upper()
            pricing_rows.append(
                {
                    "ndc": r.get("ndc", ""),
                    "ndc_description": r.get("ndc_description", ""),
                    "nadac_per_unit": r.get("nadac_per_unit", ""),
                    "pricing_unit": r.get("pricing_unit", ""),
                    "rx_or_otc": "OTC" if otc_flag == "Y" else ("Rx" if otc_flag == "N" else otc_flag),
                    "effective_date": r.get("effective_date", ""),
                    "as_of_date": r.get("as_of_date", ""),
                    "pharmacy_type_indicator": r.get("pharmacy_type_indicator", ""),
                    "classification_for_rate_setting": r.get("classification_for_rate_setting", ""),
                }
            )

        print(
            json.dumps(
                {
                    "query": {"name": args.name or None, "ndc": args.ndc or None},
                    "source": "CMS Medicaid NADAC (National Average Drug Acquisition Cost)",
                    "dataset_id": dataset_id,
                    "count": len(pricing_rows),
                    "pricing": pricing_rows,
                    "note": "NADAC reflects national average retail pharmacy acquisition cost per unit (not retail cash price or insurance copay).",
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"CMS Medicaid NADAC pricing lookup failed: {exc}"}))
        sys.exit(1)


def cmd_generics(args):
    try:
        rxcui, canonical_name, tty = resolve_rxnorm(args.name)
        if not rxcui:
            print(json.dumps({"error": f"Could not resolve '{args.name}' in RxNorm."}))
            sys.exit(1)

        rel = http_get_json(f"{RXNAV_BASE}/rxcui/{rxcui}/related.json?tty=IN+MIN+BN+SCD+SBD")
        groups = (rel.get("relatedGroup") or {}).get("conceptGroup") or []

        buckets = {"IN": [], "MIN": [], "BN": [], "SCD": [], "SBD": []}
        for g in groups:
            gtty = g.get("tty", "")
            if gtty in buckets:
                for cp in g.get("conceptProperties") or []:
                    buckets[gtty].append(
                        {
                            "rxcui": cp.get("rxcui"),
                            "name": cp.get("name"),
                            "tty": cp.get("tty"),
                        }
                    )

        # If user queried a branded product or specific clinical drug, also expand from parent ingredient
        if tty not in ("IN", "MIN") and (buckets["IN"] or buckets["MIN"]):
            parent_id = (buckets["IN"] or buckets["MIN"])[0]["rxcui"]
            try:
                prel = http_get_json(f"{RXNAV_BASE}/rxcui/{parent_id}/related.json?tty=BN+SCD+SBD")
                for g in (prel.get("relatedGroup") or {}).get("conceptGroup") or []:
                    gtty = g.get("tty", "")
                    if gtty in ("BN", "SCD", "SBD"):
                        existing_ids = {item["rxcui"] for item in buckets[gtty]}
                        for cp in g.get("conceptProperties") or []:
                            if cp.get("rxcui") not in existing_ids:
                                buckets[gtty].append(
                                    {
                                        "rxcui": cp.get("rxcui"),
                                        "name": cp.get("name"),
                                        "tty": cp.get("tty"),
                                    }
                                )
                                existing_ids.add(cp.get("rxcui"))
            except Exception:
                pass

        if tty in ("IN", "MIN") and not buckets[tty]:
            buckets[tty].append({"rxcui": rxcui, "name": canonical_name, "tty": tty})

        limit = args.limit
        print(
            json.dumps(
                {
                    "query": args.name,
                    "rxcui": rxcui,
                    "canonical_name": canonical_name,
                    "tty": tty,
                    "active_ingredients": buckets["IN"] + buckets["MIN"],
                    "brand_names": buckets["BN"][:limit] if limit > 0 else buckets["BN"],
                    "generic_clinical_drugs": buckets["SCD"][:limit] if limit > 0 else buckets["SCD"],
                    "branded_clinical_drugs": buckets["SBD"][:limit] if limit > 0 else buckets["SBD"],
                    "totals": {
                        "active_ingredients": len(buckets["IN"]) + len(buckets["MIN"]),
                        "brand_names": len(buckets["BN"]),
                        "generic_clinical_drugs": len(buckets["SCD"]),
                        "branded_clinical_drugs": len(buckets["SBD"]),
                    },
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"RxNorm generic equivalents lookup failed: {exc}"}))
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Retrieve MedlinePlus patient drug guides, CMS NADAC pricing benchmarks, and brand/generic equivalents."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_guide = sub.add_parser("guide", help="Fetch plain-language patient drug monographs from MedlinePlus Connect")
    p_guide.add_argument("--name", default="", help="Medication name (generic or brand)")
    p_guide.add_argument("--rxcui", default="", help="Optional RxNorm RxCUI")
    p_guide.set_defaults(func=cmd_guide)

    p_price = sub.add_parser("pricing", help="Query CMS Medicaid NADAC national average drug acquisition cost per unit")
    p_price.add_argument("--name", default="", help="Drug name keyword (e.g. 'lisinopril', 'metformin')")
    p_price.add_argument("--ndc", default="", help="Optional 11-digit NDC code")
    p_price.add_argument("--limit", type=int, default=10, help="Max NADAC pricing records to return (default: 10)")
    p_price.set_defaults(func=cmd_pricing)

    p_gen = sub.add_parser("generics", help="Resolve brand/generic equivalents and available strengths/dosage forms")
    p_gen.add_argument("--name", required=True, help="Medication name (brand or generic, e.g. Lipitor, metformin)")
    p_gen.add_argument("--limit", type=int, default=25, help="Max items per category (0=all, default: 25)")
    p_gen.set_defaults(func=cmd_generics)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
