#!/usr/bin/env python3
"""
Library of Congress Collections, Maps, Photos & Manuscripts CLI for Nadia.
Uses the keyless Library of Congress JSON API (https://www.loc.gov/<format>/?fo=json).
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

LOC_BASE_URL = "https://www.loc.gov"
USER_AGENT = "Nadia-Agent-LocCollectionsMaps/1.0"


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _normalize_dates(dates_str: str) -> str:
    if not dates_str:
        return ""
    cleaned = dates_str.strip()
    if re.fullmatch(r"\d{4}-\d{4}", cleaned):
        return cleaned.replace("-", "/")
    return cleaned


def _extract_description(item: dict) -> str:
    desc = item.get("description")
    if isinstance(desc, list) and desc:
        return " ".join(str(d) for d in desc)[:350]
    if isinstance(desc, str):
        return desc[:350]
    return ""


def _extract_image(item: dict) -> str:
    imgs = item.get("image_url")
    if isinstance(imgs, list) and imgs:
        return str(imgs[0])
    if isinstance(imgs, str):
        return imgs
    return ""


def _format_results(data: dict, limit: int) -> list[dict]:
    items = []
    for r in (data.get("results") or [])[:limit]:
        if not isinstance(r, dict):
            continue
        items.append(
            {
                "id": r.get("id"),
                "title": r.get("title"),
                "date": r.get("date"),
                "contributor": r.get("contributor") or [],
                "location": r.get("location") or [],
                "subject": (r.get("subject") or [])[:6],
                "original_format": r.get("original_format") or [],
                "partof": r.get("partof") or [],
                "description": _extract_description(r),
                "image_url": _extract_image(r),
                "url": r.get("url") or r.get("id"),
            }
        )
    return items


def _handle_error(exc: Exception, context: str):
    if isinstance(exc, urllib.error.HTTPError):
        print(json.dumps({"error": f"{context} (HTTP {exc.code}): {exc.reason}"}, indent=2))
    else:
        print(json.dumps({"error": f"{context}: {exc}"}, indent=2))
    sys.exit(1)


def _search_format(fmt: str, query: str, dates: str, limit: int, location: str = ""):
    q_parts = [query]
    if location:
        q_parts.append(location)
    params = {
        "fo": "json",
        "q": " ".join(p for p in q_parts if p),
        "c": str(limit),
    }
    norm_dates = _normalize_dates(dates)
    if norm_dates:
        params["dates"] = norm_dates

    url = f"{LOC_BASE_URL}/{fmt}/?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        results = _format_results(data, limit)
        pagination = data.get("pagination") if isinstance(data.get("pagination"), dict) else {}
        print(
            json.dumps(
                {
                    "format": fmt,
                    "query": query,
                    "location": location or None,
                    "dates": norm_dates or None,
                    "totalResults": pagination.get("of", len(results)),
                    "count": len(results),
                    "results": results,
                },
                indent=2,
            )
        )
    except Exception as exc:
        _handle_error(exc, f"Library of Congress {fmt} search failed")


def cmd_maps(args):
    _search_format("maps", args.query, args.dates, args.limit, location=args.location)


def cmd_photos(args):
    _search_format("photos", args.query, args.dates, args.limit)


def cmd_manuscripts(args):
    _search_format("manuscripts", args.query, args.dates, args.limit)


def cmd_collection(args):
    slug = args.slug.strip().strip("/")
    params = {
        "fo": "json",
        "c": str(args.limit),
    }
    if args.query:
        params["q"] = args.query
    url = f"{LOC_BASE_URL}/collections/{urllib.parse.quote(slug)}/?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        results = _format_results(data, args.limit)
        pagination = data.get("pagination") if isinstance(data.get("pagination"), dict) else {}
        print(
            json.dumps(
                {
                    "collection": slug,
                    "query": args.query or None,
                    "totalResults": pagination.get("of", len(results)),
                    "count": len(results),
                    "results": results,
                },
                indent=2,
            )
        )
    except Exception as exc:
        _handle_error(exc, f"Library of Congress collection '{slug}' search failed")


def cmd_item(args):
    raw_url = args.url.strip()
    if not raw_url.startswith(("http://", "https://")):
        print(json.dumps({"error": "Parameter --url must be a full https://www.loc.gov/... URL"}, indent=2))
        sys.exit(1)
    sep = "&" if "?" in raw_url else "?"
    target_url = raw_url if "fo=json" in raw_url else f"{raw_url}{sep}fo=json"
    try:
        data = http_get_json(target_url)
        item = data.get("item") if isinstance(data.get("item"), dict) else data
        resources = []
        for res in (data.get("resources") or [])[:5]:
            if isinstance(res, dict):
                resources.append(
                    {
                        "caption": res.get("caption"),
                        "image": res.get("image"),
                        "pdf": res.get("pdf"),
                        "url": res.get("url"),
                    }
                )
        out = {
            "id": item.get("id") or raw_url,
            "title": item.get("title"),
            "date": item.get("date"),
            "contributors": item.get("contributors") or item.get("contributor") or [],
            "location": item.get("location") or [],
            "subjects": item.get("subjects") or item.get("subject") or [],
            "description": item.get("description") or [],
            "notes": item.get("notes") or [],
            "repository": item.get("repository") or [],
            "call_number": item.get("call_number") or [],
            "rights": item.get("rights") or item.get("rights_advisory") or [],
            "image_url": item.get("image_url") or [],
            "resources": resources,
            "url": item.get("url") or raw_url,
        }
        print(json.dumps(out, indent=2))
    except Exception as exc:
        _handle_error(exc, f"Library of Congress item fetch failed for {raw_url}")


def main():
    parser = argparse.ArgumentParser(
        description="Search Library of Congress historic maps, photos, manuscripts, and curated collections."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_maps = sub.add_parser("maps", help="Search digitized historical maps (Sanborn, Civil War, county atlases)")
    p_maps.add_argument("--query", required=True, help="Search keywords (e.g. 'Sanborn fire insurance', 'Gettysburg')")
    p_maps.add_argument("--location", default="", help="Optional city, county, state, or country filter")
    p_maps.add_argument("--dates", default="", help="Optional year or range (e.g. '1890/1920' or '1863')")
    p_maps.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")
    p_maps.set_defaults(func=cmd_maps)

    p_photos = sub.add_parser("photos", help="Search historical prints, photographs, and FSA/OWI images")
    p_photos.add_argument("--query", required=True, help="Search keywords")
    p_photos.add_argument("--dates", default="", help="Optional year or range (e.g. '1935/1944')")
    p_photos.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")
    p_photos.set_defaults(func=cmd_photos)

    p_ms = sub.add_parser("manuscripts", help="Search letters, diaries, presidential papers, and manuscripts")
    p_ms.add_argument("--query", required=True, help="Search keywords")
    p_ms.add_argument("--dates", default="", help="Optional year or range (e.g. '1776/1783')")
    p_ms.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")
    p_ms.set_defaults(func=cmd_manuscripts)

    p_col = sub.add_parser("collection", help="Search a specific Library of Congress collection by slug")
    p_col.add_argument(
        "--slug",
        required=True,
        help="Collection slug (e.g. sanborn-maps, civil-war-maps, veterans-history-project-collection)",
    )
    p_col.add_argument("--query", default="", help="Optional keyword filter within the collection")
    p_col.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")
    p_col.set_defaults(func=cmd_collection)

    p_item = sub.add_parser("item", help="Fetch full bibliographic metadata and media links for a LOC item URL")
    p_item.add_argument("--url", required=True, help="Library of Congress item permalink URL")
    p_item.set_defaults(func=cmd_item)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
