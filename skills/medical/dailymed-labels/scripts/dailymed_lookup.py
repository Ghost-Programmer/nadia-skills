#!/usr/bin/env python3
"""
NLM DailyMed REST API v2 CLI for Nadia.
Provides keyless access to official FDA Structured Product Labeling (SPL) documents,
clinical label sections parsed from HL7 SPL XML, and official product media URLs.
"""

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

DAILYMED_BASE = "https://dailymed.nlm.nih.gov/dailymed/services/v2"
DAILYMED_WEB = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid="
USER_AGENT = "Nadia-Agent-DailyMedLabels/1.0"

# Official HL7 LOINC section codes mapped to clean clinical section keys
LOINC_SECTION_MAP = {
    "34066-1": "boxed_warning",
    "34067-9": "indications_and_usage",
    "34068-7": "dosage_and_administration",
    "34070-3": "contraindications",
    "43685-7": "warnings_and_precautions",
    "34071-1": "warnings_and_precautions",
    "42232-9": "warnings_and_precautions",
    "34084-4": "adverse_reactions",
    "34073-7": "drug_interactions",
    "42228-7": "pregnancy_and_lactation",
    "34077-8": "pregnancy_and_lactation",
    "77290-5": "pregnancy_and_lactation",
    "77291-3": "pregnancy_and_lactation",
    "34080-2": "pregnancy_and_lactation",
    "43684-0": "pregnancy_and_lactation",
}

TITLE_FALLBACK_PATTERNS = [
    ("boxed_warning", re.compile(r"boxed\s+warning|warning:\s", re.I)),
    ("indications_and_usage", re.compile(r"indications\s+and\s+usage", re.I)),
    ("dosage_and_administration", re.compile(r"dosage\s+and\s+administration", re.I)),
    ("contraindications", re.compile(r"contraindications", re.I)),
    ("warnings_and_precautions", re.compile(r"warnings\s+and\s+precautions|^warnings$|^precautions$", re.I)),
    ("adverse_reactions", re.compile(r"adverse\s+reactions", re.I)),
    ("drug_interactions", re.compile(r"drug\s+interactions", re.I)),
    ("pregnancy_and_lactation", re.compile(r"pregnancy|lactation|nursing\s+mothers|use\s+in\s+specific\s+populations", re.I)),
]

SECTION_ALIASES = {
    "boxed": "boxed_warning",
    "boxed_warning": "boxed_warning",
    "black_box": "boxed_warning",
    "indications": "indications_and_usage",
    "indications_and_usage": "indications_and_usage",
    "dosage": "dosage_and_administration",
    "dosage_and_administration": "dosage_and_administration",
    "contraindications": "contraindications",
    "contra": "contraindications",
    "warnings": "warnings_and_precautions",
    "precautions": "warnings_and_precautions",
    "warnings_and_precautions": "warnings_and_precautions",
    "adverse": "adverse_reactions",
    "adverse_reactions": "adverse_reactions",
    "side_effects": "adverse_reactions",
    "interactions": "drug_interactions",
    "drug_interactions": "drug_interactions",
    "pregnancy": "pregnancy_and_lactation",
    "lactation": "pregnancy_and_lactation",
    "pregnancy_and_lactation": "pregnancy_and_lactation",
}


def http_get_bytes(url: str, accept: str = "application/json") -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": accept},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def http_get_json(url: str) -> dict:
    return json.loads(http_get_bytes(url, accept="application/json").decode("utf-8"))


def local_tag(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def clean_whitespace(text: str) -> str:
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    non_empty = [ln for ln in lines if ln]
    return "\n".join(non_empty)


def extract_element_text(elem: ET.Element) -> str:
    parts: list[str] = []

    def walk(node: ET.Element):
        tname = local_tag(node.tag)
        if tname in ("paragraph", "item", "tr", "title"):
            parts.append("\n")
        if tname == "item":
            parts.append("- ")
        if node.text:
            parts.append(node.text)
        for child in node:
            walk(child)
            if child.tail:
                parts.append(child.tail)
        if tname in ("paragraph", "tr", "title"):
            parts.append("\n")
        elif tname in ("td", "th"):
            parts.append(" | ")

    walk(elem)
    return clean_whitespace("".join(parts))


def cmd_search(args):
    if not args.name and not args.ndc and not args.rxcui:
        print(json.dumps({"error": "Provide at least one of --name, --ndc, or --rxcui."}))
        sys.exit(1)

    params = {"pagesize": str(args.limit), "page": "1"}
    if args.name:
        params["drug_name"] = args.name.strip()
    if args.ndc:
        params["ndc"] = args.ndc.strip()
    if args.rxcui:
        params["rxcui"] = str(args.rxcui).strip()

    url = f"{DAILYMED_BASE}/spls.json?{urllib.parse.urlencode(params)}"
    try:
        payload = http_get_json(url)
        items = payload.get("data") or []
        meta = payload.get("metadata") or {}
        results = []
        for item in items[: args.limit]:
            setid = item.get("setid", "")
            results.append(
                {
                    "setid": setid,
                    "title": item.get("title", ""),
                    "spl_version": item.get("spl_version"),
                    "published_date": item.get("published_date", ""),
                    "dailymed_url": f"{DAILYMED_WEB}{setid}" if setid else "",
                    "xml_url": f"{DAILYMED_BASE}/spls/{setid}.xml" if setid else "",
                }
            )
        print(
            json.dumps(
                {
                    "query": {
                        "name": args.name or None,
                        "ndc": args.ndc or None,
                        "rxcui": args.rxcui or None,
                    },
                    "total_elements": meta.get("total_elements", len(results)),
                    "count": len(results),
                    "results": results,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"DailyMed SPL search failed: {exc}"}))
        sys.exit(1)


def parse_spl_xml(xml_bytes: bytes, setid: str, max_chars: int = 6000) -> dict:
    root = ET.fromstring(xml_bytes)

    doc_title = ""
    effective_time = ""
    version_number = ""
    labeler = ""

    for child in root:
        tag = local_tag(child.tag)
        if tag == "title" and not doc_title:
            doc_title = clean_whitespace("".join(child.itertext()))
        elif tag == "effectiveTime" and not effective_time:
            effective_time = child.attrib.get("value", "")
        elif tag == "versionNumber" and not version_number:
            version_number = child.attrib.get("value", "")
        elif tag == "author" and not labeler:
            for sub in child.iter():
                if local_tag(sub.tag) == "name" and sub.text and sub.text.strip():
                    labeler = sub.text.strip()
                    break

    sections: dict[str, list[str]] = {
        "boxed_warning": [],
        "indications_and_usage": [],
        "dosage_and_administration": [],
        "contraindications": [],
        "warnings_and_precautions": [],
        "adverse_reactions": [],
        "drug_interactions": [],
        "pregnancy_and_lactation": [],
    }

    for elem in root.iter():
        if local_tag(elem.tag) != "section":
            continue

        sec_code = ""
        sec_title = ""
        for ch in elem:
            ctag = local_tag(ch.tag)
            if ctag == "code":
                sec_code = ch.attrib.get("code", "")
            elif ctag == "title":
                sec_title = clean_whitespace("".join(ch.itertext()))

        canonical_key = LOINC_SECTION_MAP.get(sec_code)
        if not canonical_key and sec_title:
            for key, pattern in TITLE_FALLBACK_PATTERNS:
                if pattern.search(sec_title):
                    canonical_key = key
                    break

        if not canonical_key:
            continue

        text_content = extract_element_text(elem)
        if text_content and text_content not in sections[canonical_key]:
            sections[canonical_key].append(text_content)

    final_sections = {}
    for key, blocks in sections.items():
        if not blocks:
            final_sections[key] = ""
            continue
        # Deduplicate blocks where one is a substring of an already-captured parent section
        deduped = []
        for b in blocks:
            if any(b in existing for existing in deduped):
                continue
            deduped = [existing for existing in deduped if existing not in b]
            deduped.append(b)
        combined = "\n\n".join(deduped)
        if max_chars > 0 and len(combined) > max_chars:
            combined = combined[:max_chars].rstrip() + "... [truncated; pass --max-chars 0 for full section]"
        final_sections[key] = combined

    return {
        "setid": setid,
        "title": doc_title,
        "labeler": labeler,
        "effective_time": effective_time,
        "version_number": version_number,
        "dailymed_url": f"{DAILYMED_WEB}{setid}",
        "sections": final_sections,
    }


def cmd_label(args):
    setid = args.setid.strip()
    url = f"{DAILYMED_BASE}/spls/{urllib.parse.quote(setid)}.xml"
    try:
        xml_bytes = http_get_bytes(url, accept="*/*")
        parsed = parse_spl_xml(xml_bytes, setid, max_chars=args.max_chars)

        if args.section and args.section.lower() != "all":
            requested = [s.strip().lower() for s in args.section.split(",") if s.strip()]
            filtered = {}
            for req in requested:
                mapped = SECTION_ALIASES.get(req, req)
                if mapped in parsed["sections"]:
                    filtered[mapped] = parsed["sections"][mapped]
            if not filtered:
                print(
                    json.dumps(
                        {
                            "error": f"Unknown section filter '{args.section}'. Valid sections: {', '.join(parsed['sections'].keys())}"
                        }
                    )
                )
                sys.exit(1)
            parsed["sections"] = filtered

        print(json.dumps(parsed, indent=2))
    except Exception as exc:
        print(json.dumps({"error": f"DailyMed SPL label retrieval failed for setid '{setid}': {exc}"}))
        sys.exit(1)


def cmd_media(args):
    setid = args.setid.strip()
    url = f"{DAILYMED_BASE}/spls/{urllib.parse.quote(setid)}/media.json"
    try:
        payload = http_get_json(url)
        media_list = (payload.get("data") or {}).get("media") or []
        results = []
        for item in media_list:
            results.append(
                {
                    "name": item.get("name", ""),
                    "mime_type": item.get("mime_type", ""),
                    "url": item.get("url", ""),
                }
            )
        print(
            json.dumps(
                {
                    "setid": setid,
                    "dailymed_url": f"{DAILYMED_WEB}{setid}",
                    "count": len(results),
                    "media": results,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"DailyMed media lookup failed for setid '{setid}': {exc}"}))
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Query NLM DailyMed REST API v2 for FDA SPL drug labels, parsed clinical sections, and media."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search DailyMed SPL labels by drug name, NDC, or RxCUI")
    p_search.add_argument("--name", default="", help="Drug name (generic or brand)")
    p_search.add_argument("--ndc", default="", help="NDC code")
    p_search.add_argument("--rxcui", default="", help="RxNorm Concept Unique Identifier")
    p_search.add_argument("--limit", type=int, default=10, help="Max SPL documents to return (default: 10)")
    p_search.set_defaults(func=cmd_search)

    p_label = sub.add_parser("label", help="Fetch and parse clinical sections from an HL7 SPL XML label")
    p_label.add_argument("--setid", required=True, help="DailyMed SPL Set ID UUID")
    p_label.add_argument(
        "--section",
        default="all",
        help="Optional section filter (e.g. boxed_warning, indications, dosage, contraindications, warnings, adverse_reactions, drug_interactions, pregnancy, or comma-separated list)",
    )
    p_label.add_argument(
        "--max-chars",
        type=int,
        default=6000,
        help="Max characters per section before truncating (0 for full text, default: 6000)",
    )
    p_label.set_defaults(func=cmd_label)

    p_media = sub.add_parser("media", help="Fetch official pill and package image URLs for an SPL Set ID")
    p_media.add_argument("--setid", required=True, help="DailyMed SPL Set ID UUID")
    p_media.set_defaults(func=cmd_media)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
