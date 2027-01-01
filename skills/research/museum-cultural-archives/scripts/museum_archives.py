#!/usr/bin/env python3
"""
Museum & Cultural Heritage Archives CLI for Nadia.
Supports:
  - Metropolitan Museum of Art Collection API (keyless)
  - Digital Public Library of America (DPLA) API v2 (nadia.prop.dpla.apiKey / DPLA_API_KEY)
  - Smithsonian Open Access EDAN API (nadia.prop.smithsonian.apiKey / SMITHSONIAN_API_KEY)
"""

import argparse
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

MET_SEARCH_URL = "https://collectionapi.metmuseum.org/public/collection/v1.1/search"
MET_OBJECT_URL = "https://collectionapi.metmuseum.org/public/collection/v1/objects"
DPLA_ITEMS_URL = "https://api.dp.la/v2/items"
SMITHSONIAN_SEARCH_URL = "https://api.si.edu/openaccess/api/v1.0/search"
USER_AGENT = "Nadia-Agent-MuseumArchives/1.0"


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


def http_get_json(url: str, headers: dict | None = None) -> dict:
    req_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _handle_error(exc: Exception, context: str):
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


def cmd_met(args):
    limit = max(1, min(args.limit, 25))
    params = {"q": args.query, "limit": str(limit), "offset": "0"}
    if args.has_images:
        params["hasImages"] = "true"
    if args.date_begin is not None or args.date_end is not None:
        # Met API requires both dateBegin and dateEnd when filtering by date
        params["dateBegin"] = str(args.date_begin if args.date_begin is not None else -5000)
        params["dateEnd"] = str(args.date_end if args.date_end is not None else 2026)

    search_url = f"{MET_SEARCH_URL}?{urllib.parse.urlencode(params)}"
    try:
        search_data = http_get_json(search_url)
        total = search_data.get("total", 0) or 0
        object_ids = search_data.get("objectIDs") or []
        objects = []
        for oid in object_ids[:limit]:
            try:
                obj = http_get_json(f"{MET_OBJECT_URL}/{oid}")
                objects.append(
                    {
                        "objectID": obj.get("objectID"),
                        "title": obj.get("title"),
                        "artistDisplayName": obj.get("artistDisplayName"),
                        "artistDisplayBio": obj.get("artistDisplayBio"),
                        "objectDate": obj.get("objectDate"),
                        "objectBeginDate": obj.get("objectBeginDate"),
                        "objectEndDate": obj.get("objectEndDate"),
                        "department": obj.get("department"),
                        "culture": obj.get("culture"),
                        "period": obj.get("period"),
                        "medium": obj.get("medium"),
                        "dimensions": obj.get("dimensions"),
                        "classification": obj.get("classification"),
                        "creditLine": obj.get("creditLine"),
                        "isPublicDomain": obj.get("isPublicDomain"),
                        "primaryImageSmall": obj.get("primaryImageSmall"),
                        "objectURL": obj.get("objectURL"),
                    }
                )
            except Exception:
                continue
        print(
            json.dumps(
                {
                    "source": "Metropolitan Museum of Art",
                    "query": args.query,
                    "totalMatchingIDs": total,
                    "count": len(objects),
                    "objects": objects,
                },
                indent=2,
            )
        )
    except Exception as exc:
        _handle_error(exc, "Met Museum Collection API search failed")


def cmd_dpla(args):
    api_key = load_nadia_property("nadia.prop.dpla.apiKey", "DPLA_API_KEY")
    if not api_key:
        print(
            json.dumps(
                {
                    "error": (
                        "Missing required property nadia.prop.dpla.apiKey in ~/.nadia/nadia.properties "
                        "(or DPLA_API_KEY environment variable). Request a free API key at "
                        "https://pro.dp.la/developers/policies#get-a-key."
                    )
                },
                indent=2,
            )
        )
        sys.exit(1)

    params = {
        "q": args.query,
        "page_size": str(args.limit),
        "api_key": api_key,
    }
    if args.state:
        params["sourceResource.spatial.state"] = args.state
    if args.after:
        params["sourceResource.date.after"] = args.after
    if args.before:
        params["sourceResource.date.before"] = args.before

    url = f"{DPLA_ITEMS_URL}?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        docs = data.get("docs") or []
        items = []
        for doc in docs[: args.limit]:
            sr = doc.get("sourceResource") if isinstance(doc.get("sourceResource"), dict) else {}
            provider = doc.get("provider") if isinstance(doc.get("provider"), dict) else {}
            date_field = sr.get("date")
            if isinstance(date_field, list) and date_field:
                display_date = date_field[0].get("displayDate") if isinstance(date_field[0], dict) else str(date_field[0])
            elif isinstance(date_field, dict):
                display_date = date_field.get("displayDate")
            else:
                display_date = date_field

            desc = sr.get("description")
            if isinstance(desc, list):
                desc = " ".join(str(x) for x in desc)
            spatial_names = []
            for sp in sr.get("spatial") or []:
                if isinstance(sp, dict) and sp.get("name"):
                    spatial_names.append(sp["name"])
                elif isinstance(sp, str):
                    spatial_names.append(sp)
            subjects = []
            for subj in (sr.get("subject") or [])[:6]:
                if isinstance(subj, dict) and subj.get("name"):
                    subjects.append(subj["name"])
                elif isinstance(subj, str):
                    subjects.append(subj)

            items.append(
                {
                    "id": doc.get("id"),
                    "title": sr.get("title"),
                    "creator": sr.get("creator"),
                    "date": display_date,
                    "spatial": spatial_names,
                    "subjects": subjects,
                    "description": str(desc or "")[:350],
                    "dataProvider": doc.get("dataProvider"),
                    "provider": provider.get("name"),
                    "rights": sr.get("rights"),
                    "thumbnail": doc.get("object"),
                    "url": doc.get("isShownAt"),
                }
            )
        print(
            json.dumps(
                {
                    "source": "Digital Public Library of America (DPLA)",
                    "query": args.query,
                    "totalCount": data.get("count", len(items)),
                    "count": len(items),
                    "items": items,
                },
                indent=2,
            )
        )
    except Exception as exc:
        _handle_error(exc, "DPLA API v2 search failed")


def cmd_smithsonian(args):
    api_key = load_nadia_property("nadia.prop.smithsonian.apiKey", "SMITHSONIAN_API_KEY")
    if not api_key:
        print(
            json.dumps(
                {
                    "error": (
                        "Missing required property nadia.prop.smithsonian.apiKey in ~/.nadia/nadia.properties "
                        "(or SMITHSONIAN_API_KEY environment variable). Request a free api.data.gov key at "
                        "https://api.data.gov/signup/."
                    )
                },
                indent=2,
            )
        )
        sys.exit(1)

    query = args.query
    if args.unit_code:
        query = f"{query} AND unit_code:{args.unit_code.upper()}"

    params = {
        "q": query,
        "rows": str(args.limit),
        "api_key": api_key,
    }
    url = f"{SMITHSONIAN_SEARCH_URL}?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        response = data.get("response") if isinstance(data.get("response"), dict) else {}
        rows = response.get("rows") or []
        items = []
        for row in rows[: args.limit]:
            content = row.get("content") if isinstance(row.get("content"), dict) else {}
            dnr = content.get("descriptiveNonRepeating") if isinstance(content.get("descriptiveNonRepeating"), dict) else {}
            idx = content.get("indexedStructured") if isinstance(content.get("indexedStructured"), dict) else {}
            freetext = content.get("freetext") if isinstance(content.get("freetext"), dict) else {}

            media_url = ""
            online_media = dnr.get("online_media") if isinstance(dnr.get("online_media"), dict) else {}
            media_list = online_media.get("media") or []
            if isinstance(media_list, list) and media_list and isinstance(media_list[0], dict):
                media_url = media_list[0].get("thumbnail") or media_list[0].get("content") or ""

            notes = []
            for n in (freetext.get("notes") or [])[:2]:
                if isinstance(n, dict) and n.get("content"):
                    notes.append(str(n["content"])[:250])

            items.append(
                {
                    "id": row.get("id"),
                    "title": row.get("title"),
                    "unitCode": row.get("unitCode") or dnr.get("unit_code"),
                    "dataSource": dnr.get("data_source"),
                    "dates": idx.get("date") or [],
                    "places": idx.get("place") or [],
                    "topics": (idx.get("topic") or [])[:6],
                    "notes": notes,
                    "mediaUrl": media_url,
                    "recordLink": dnr.get("record_link") or dnr.get("guid") or "",
                }
            )
        print(
            json.dumps(
                {
                    "source": "Smithsonian Open Access",
                    "query": args.query,
                    "unitCode": args.unit_code.upper() if args.unit_code else None,
                    "rowCount": response.get("rowCount", len(items)),
                    "count": len(items),
                    "items": items,
                },
                indent=2,
            )
        )
    except Exception as exc:
        _handle_error(exc, "Smithsonian Open Access API search failed")


def main():
    parser = argparse.ArgumentParser(
        description="Search Met Museum (keyless), DPLA, and Smithsonian Open Access cultural heritage archives."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_met = sub.add_parser("met", help="Search Metropolitan Museum of Art Open Access Collection (keyless)")
    p_met.add_argument("--query", required=True, help="Search keywords (artifact, artist, culture, period)")
    p_met.add_argument("--has-images", action="store_true", help="Restrict results to objects with digitized images")
    p_met.add_argument("--date-begin", type=int, default=None, help="Optional start year (negative for BCE, e.g. -500)")
    p_met.add_argument("--date-end", type=int, default=None, help="Optional end year (e.g. 1900)")
    p_met.add_argument("--limit", type=int, default=8, help="Max objects to fetch details for (default: 8, max: 25)")
    p_met.set_defaults(func=cmd_met)

    p_dpla = sub.add_parser("dpla", help="Search Digital Public Library of America (requires nadia.prop.dpla.apiKey)")
    p_dpla.add_argument("--query", required=True, help="Search keywords")
    p_dpla.add_argument("--state", default="", help="Optional US state filter (e.g., Ohio, Massachusetts)")
    p_dpla.add_argument("--after", default="", help="Optional start date YYYY or YYYY-MM-DD")
    p_dpla.add_argument("--before", default="", help="Optional end date YYYY or YYYY-MM-DD")
    p_dpla.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")
    p_dpla.set_defaults(func=cmd_dpla)

    p_si = sub.add_parser(
        "smithsonian",
        help="Search Smithsonian Open Access EDAN API (requires nadia.prop.smithsonian.apiKey)",
    )
    p_si.add_argument("--query", required=True, help="Search keywords")
    p_si.add_argument(
        "--unit-code",
        default="",
        help="Optional Smithsonian unit code (e.g., NMAH, NASM, NMNH, NPG, SAAM, NMAAHC)",
    )
    p_si.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")
    p_si.set_defaults(func=cmd_smithsonian)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
