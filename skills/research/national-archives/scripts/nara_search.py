#!/usr/bin/env python3
"""
US National Archives (NARA) Catalog API v2 CLI for Nadia.
Searches NARA archival descriptions, retrieves full records by NAID, and
queries digitized citizen archivist transcriptions/OCR.
Reads nadia.prop.nara.apiKey from ~/.nadia/nadia.properties (fallback: NARA_API_KEY).
"""

import argparse
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

NARA_SEARCH_URL = "https://catalog.archives.gov/api/v2/records/search"
USER_AGENT = "Nadia-Agent-NationalArchives/1.0"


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


def get_nara_key() -> str:
    key = load_nadia_property("nadia.prop.nara.apiKey", "NARA_API_KEY")
    if not key:
        print(
            json.dumps(
                {
                    "error": (
                        "Missing required property nadia.prop.nara.apiKey in ~/.nadia/nadia.properties "
                        "(or NARA_API_KEY environment variable). Request a free API key at "
                        "https://www.archives.gov/developer."
                    )
                },
                indent=2,
            )
        )
        sys.exit(1)
    return key


def http_get_json(url: str, headers: dict | None = None) -> dict:
    req_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _unwrap_record(hit: dict) -> dict:
    source = hit.get("_source") if isinstance(hit, dict) else {}
    if not isinstance(source, dict):
        return {}
    rec = source.get("record")
    if isinstance(rec, dict):
        return rec
    return source


def _format_dates(rec: dict) -> str:
    for field in ("inclusiveDates", "productionDates", "coverageDates", "broadcastDates", "copyrightDates"):
        val = rec.get(field)
        if isinstance(val, dict):
            logical = val.get("logicalDate") or ""
            start = val.get("startDate") or ""
            end = val.get("endDate") or ""
            if logical:
                return str(logical)
            if start or end:
                return f"{start} - {end}".strip(" -")
        elif isinstance(val, list) and val:
            first = val[0]
            if isinstance(first, dict):
                logical = first.get("logicalDate") or ""
                if logical:
                    return str(logical)
            elif first:
                return str(first)
        elif isinstance(val, str) and val:
            return val
    return ""


def _extract_record_group(rec: dict) -> str:
    rg = rec.get("recordGroupNumber")
    if rg:
        return str(rg)
    for anc in rec.get("ancestors") or []:
        if isinstance(anc, dict) and anc.get("recordGroupNumber"):
            return str(anc.get("recordGroupNumber"))
    return ""


def _extract_creators(rec: dict) -> list[str]:
    creators = []
    for c in rec.get("creators") or []:
        if isinstance(c, dict):
            name = c.get("heading") or c.get("name") or c.get("creatorType")
            if name:
                creators.append(str(name))
        elif isinstance(c, str):
            creators.append(c)
    return creators


def _extract_digital_objects(rec: dict, max_objects: int = 5) -> list[dict]:
    objs = []
    for obj in (rec.get("digitalObjects") or [])[:max_objects]:
        if not isinstance(obj, dict):
            continue
        objs.append(
            {
                "objectId": obj.get("objectId"),
                "objectType": obj.get("objectType"),
                "objectUrl": obj.get("objectUrl"),
                "objectDescription": (obj.get("objectDescription") or "")[:250],
            }
        )
    return objs


def _extract_transcriptions(hit: dict, rec: dict) -> list[str]:
    snippets: list[str] = []
    source = hit.get("_source") if isinstance(hit, dict) else {}

    def _collect(node):
        if not node:
            return
        if isinstance(node, str):
            cleaned = " ".join(node.split())
            if cleaned:
                snippets.append(cleaned[:500])
        elif isinstance(node, dict):
            for key in ("text", "transcription", "extractedText", "ocrText", "content"):
                if node.get(key):
                    _collect(node.get(key))
        elif isinstance(node, list):
            for item in node[:5]:
                _collect(item)

    if isinstance(source, dict):
        for k in ("transcriptions", "transcription", "extractedText", "ocr"):
            if source.get(k):
                _collect(source.get(k))
    for k in ("transcriptions", "transcription", "extractedText", "ocr"):
        if rec.get(k):
            _collect(rec.get(k))
    for obj in (rec.get("digitalObjects") or [])[:5]:
        if isinstance(obj, dict):
            for k in ("transcription", "transcriptions", "extractedText", "ocr"):
                if obj.get(k):
                    _collect(obj.get(k))

    # Deduplicate preserving order
    seen = set()
    unique = []
    for s in snippets:
        if s not in seen:
            seen.add(s)
            unique.append(s)
    return unique[:5]


def _get_hits(data: dict) -> tuple[int, list[dict]]:
    body = data.get("body") if isinstance(data.get("body"), dict) else data
    hits_block = body.get("hits") if isinstance(body, dict) else {}
    if not isinstance(hits_block, dict):
        return 0, []
    total_raw = hits_block.get("total", 0)
    total = total_raw.get("value", 0) if isinstance(total_raw, dict) else int(total_raw or 0)
    hits = hits_block.get("hits") or []
    return total, hits


def _handle_http_error(exc: Exception, context: str):
    if isinstance(exc, urllib.error.HTTPError):
        body = ""
        try:
            body = exc.read().decode("utf-8", errors="ignore")[:300]
        except Exception:
            pass
        print(json.dumps({"error": f"{context} (HTTP {exc.code}): {exc.reason}", "details": body}, indent=2))
    else:
        print(json.dumps({"error": f"{context}: {exc}"}, indent=2))
    sys.exit(1)


def cmd_search(args):
    api_key = get_nara_key()
    params = {
        "q": args.query,
        "limit": str(args.limit),
    }
    if args.record_group:
        params["recordGroupNumber"] = str(args.record_group)
    if args.level:
        params["levelOfDescription"] = args.level
    if args.start_year:
        params["startDate"] = str(args.start_year)
    if args.end_year:
        params["endDate"] = str(args.end_year)

    url = f"{NARA_SEARCH_URL}?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url, {"x-api-key": api_key})
        total, hits = _get_hits(data)
        records = []
        for hit in hits[: args.limit]:
            rec = _unwrap_record(hit)
            naid = rec.get("naId") or hit.get("_id")
            scope = rec.get("scopeAndContentNote") or ""
            records.append(
                {
                    "naId": naid,
                    "title": rec.get("title"),
                    "levelOfDescription": rec.get("levelOfDescription"),
                    "recordGroupNumber": _extract_record_group(rec),
                    "dates": _format_dates(rec),
                    "creators": _extract_creators(rec),
                    "scopeAndContentNote": str(scope)[:350],
                    "digitalObjectCount": len(rec.get("digitalObjects") or []),
                    "catalogUrl": f"https://catalog.archives.gov/id/{naid}" if naid else "",
                }
            )
        print(
            json.dumps(
                {
                    "query": args.query,
                    "recordGroup": args.record_group or None,
                    "level": args.level or None,
                    "totalHits": total,
                    "count": len(records),
                    "records": records,
                },
                indent=2,
            )
        )
    except Exception as exc:
        _handle_http_error(exc, "NARA Catalog search failed")


def cmd_record(args):
    api_key = get_nara_key()
    params = {"naId": str(args.naid)}
    url = f"{NARA_SEARCH_URL}?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url, {"x-api-key": api_key})
        _, hits = _get_hits(data)
        if not hits:
            print(json.dumps({"error": f"No NARA catalog record found for NAID {args.naid}"}, indent=2))
            sys.exit(1)

        hit = hits[0]
        rec = _unwrap_record(hit)
        naid = rec.get("naId") or args.naid
        ancestors = []
        for anc in rec.get("ancestors") or []:
            if isinstance(anc, dict):
                ancestors.append(
                    {
                        "naId": anc.get("naId"),
                        "title": anc.get("title"),
                        "levelOfDescription": anc.get("levelOfDescription"),
                        "recordGroupNumber": anc.get("recordGroupNumber"),
                    }
                )
        result = {
            "naId": naid,
            "title": rec.get("title"),
            "levelOfDescription": rec.get("levelOfDescription"),
            "recordGroupNumber": _extract_record_group(rec),
            "dates": _format_dates(rec),
            "creators": _extract_creators(rec),
            "scopeAndContentNote": rec.get("scopeAndContentNote"),
            "generalRecordsTypes": rec.get("generalRecordsTypes") or [],
            "accessRestriction": rec.get("accessRestriction"),
            "useRestriction": rec.get("useRestriction"),
            "physicalOccurrences": rec.get("physicalOccurrences") or [],
            "ancestors": ancestors,
            "digitalObjects": _extract_digital_objects(rec, max_objects=10),
            "transcriptions": _extract_transcriptions(hit, rec),
            "catalogUrl": f"https://catalog.archives.gov/id/{naid}",
        }
        print(json.dumps(result, indent=2))
    except Exception as exc:
        _handle_http_error(exc, f"NARA record lookup failed for NAID {args.naid}")


def cmd_transcriptions(args):
    api_key = get_nara_key()
    params = {
        "q": args.query,
        "availableOnline": "true",
        "limit": str(args.limit),
    }
    url = f"{NARA_SEARCH_URL}?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url, {"x-api-key": api_key})
        total, hits = _get_hits(data)
        items = []
        for hit in hits[: args.limit]:
            rec = _unwrap_record(hit)
            naid = rec.get("naId") or hit.get("_id")
            snippets = _extract_transcriptions(hit, rec)
            items.append(
                {
                    "naId": naid,
                    "title": rec.get("title"),
                    "recordGroupNumber": _extract_record_group(rec),
                    "dates": _format_dates(rec),
                    "transcriptionSnippets": snippets,
                    "digitalObjects": _extract_digital_objects(rec, max_objects=3),
                    "catalogUrl": f"https://catalog.archives.gov/id/{naid}" if naid else "",
                }
            )
        print(
            json.dumps(
                {
                    "query": args.query,
                    "availableOnline": True,
                    "totalHits": total,
                    "count": len(items),
                    "items": items,
                },
                indent=2,
            )
        )
    except Exception as exc:
        _handle_http_error(exc, "NARA transcriptions search failed")


def main():
    parser = argparse.ArgumentParser(
        description="Search US National Archives (NARA) Catalog API v2 records and citizen transcriptions."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search NARA archival descriptions")
    p_search.add_argument("--query", required=True, help="Search keywords (person, event, ship, regiment, topic)")
    p_search.add_argument("--record-group", default="", help="Optional NARA Record Group number (e.g., 15, 29, 94)")
    p_search.add_argument(
        "--level",
        default="",
        help="Optional description level (recordGroup, collection, series, fileUnit, item)",
    )
    p_search.add_argument("--start-year", type=int, default=0, help="Optional start year (YYYY)")
    p_search.add_argument("--end-year", type=int, default=0, help="Optional end year (YYYY)")
    p_search.add_argument("--limit", type=int, default=10, help="Max records to return (default: 10)")
    p_search.set_defaults(func=cmd_search)

    p_rec = sub.add_parser("record", help="Fetch full NARA catalog metadata by National Archives Identifier (NAID)")
    p_rec.add_argument("--naid", required=True, help="National Archives Identifier (numeric NAID)")
    p_rec.set_defaults(func=cmd_record)

    p_trans = sub.add_parser("transcriptions", help="Search digitized NARA records with citizen transcriptions/OCR")
    p_trans.add_argument("--query", required=True, help="Keywords to search in digitized records and transcriptions")
    p_trans.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")
    p_trans.set_defaults(func=cmd_transcriptions)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
