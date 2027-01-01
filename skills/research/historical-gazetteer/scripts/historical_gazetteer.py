#!/usr/bin/env python3
"""
Historical Gazetteer & Ancient Places CLI for Nadia (Keyless).
Resolves ancient, medieval, and archaic place names to modern (latitude, longitude)
coordinates using Pleiades, World Historical Gazetteer (WHG), and Wikidata.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

PLEIADES_PLACE_URL = "https://pleiades.stoa.org/places/{place_id}/json"
PLEIADES_SEARCH_RSS = "https://pleiades.stoa.org/search_rss"
WHG_INDEX_URL = "https://whgazetteer.org/api/index/"
WIKIDATA_API_URL = "https://www.wikidata.org/w/api.php"
USER_AGENT = "Nadia-Agent-HistoricalGazetteer/1.0 (https://github.com/Ghost-Programmer/nadia-skills)"


def http_get_bytes(url: str, accept: str = "application/json") -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read()


def http_get_json(url: str) -> dict:
    return json.loads(http_get_bytes(url, accept="application/json").decode("utf-8"))


def _extract_coords_from_geometry(geom: dict | None) -> tuple[float | None, float | None]:
    if not isinstance(geom, dict):
        return None, None
    gtype = geom.get("type")
    coords = geom.get("coordinates")
    if gtype == "Point" and isinstance(coords, list) and len(coords) >= 2:
        return float(coords[1]), float(coords[0])
    if gtype == "MultiPoint" and isinstance(coords, list) and coords:
        return float(coords[0][1]), float(coords[0][0])
    if gtype == "LineString" and isinstance(coords, list) and coords:
        mid = coords[len(coords) // 2]
        return float(mid[1]), float(mid[0])
    if gtype == "Polygon" and isinstance(coords, list) and coords and coords[0]:
        ring = coords[0]
        lons = [pt[0] for pt in ring if isinstance(pt, list) and len(pt) >= 2]
        lats = [pt[1] for pt in ring if isinstance(pt, list) and len(pt) >= 2]
        if lons and lats:
            return round(sum(lats) / len(lats), 6), round(sum(lons) / len(lons), 6)
    if gtype == "MultiPolygon" and isinstance(coords, list) and coords and coords[0] and coords[0][0]:
        ring = coords[0][0]
        lons = [pt[0] for pt in ring if isinstance(pt, list) and len(pt) >= 2]
        lats = [pt[1] for pt in ring if isinstance(pt, list) and len(pt) >= 2]
        if lons and lats:
            return round(sum(lats) / len(lats), 6), round(sum(lons) / len(lons), 6)
    if gtype == "GeometryCollection":
        for sub in geom.get("geometries") or []:
            lat, lon = _extract_coords_from_geometry(sub)
            if lat is not None and lon is not None:
                return lat, lon
    return None, None


def _parse_pleiades_place(data: dict) -> dict:
    repr_pt = data.get("reprPoint")
    lat = float(repr_pt[1]) if isinstance(repr_pt, list) and len(repr_pt) >= 2 else None
    lon = float(repr_pt[0]) if isinstance(repr_pt, list) and len(repr_pt) >= 2 else None
    names = []
    for n in (data.get("names") or [])[:12]:
        if isinstance(n, dict):
            val = n.get("attested") or n.get("romanized") or n.get("nameTransliterated")
            if val:
                names.append(val)
    pid = str(data.get("id", ""))
    return {
        "source": "Pleiades",
        "placeId": pid,
        "title": data.get("title"),
        "description": data.get("description"),
        "placeTypes": data.get("placeTypes") or [],
        "names": names,
        "latitude": lat,
        "longitude": lon,
        "bbox": data.get("bbox"),
        "uri": data.get("uri") or (f"https://pleiades.stoa.org/places/{pid}" if pid else ""),
    }


def _query_whg(name: str, country: str = "", fclasses: str = "", limit: int = 10) -> list[dict]:
    params = {"name": name}
    if country:
        params["countries"] = country.upper()
    if fclasses:
        params["fclasses"] = fclasses.upper()
    url = f"{WHG_INDEX_URL}?{urllib.parse.urlencode(params)}"
    data = http_get_json(url)
    features = data.get("features") or []
    places = []
    for feat in features[:limit]:
        if not isinstance(feat, dict):
            continue
        props = feat.get("properties") if isinstance(feat.get("properties"), dict) else {}
        lat, lon = _extract_coords_from_geometry(feat.get("geometry"))
        if lat is None and isinstance(feat.get("geometries"), list):
            for g in feat["geometries"]:
                lat, lon = _extract_coords_from_geometry(g)
                if lat is not None:
                    break
        whg_id = props.get("index_id") or props.get("place_id") or props.get("whg_id") or feat.get("@id") or feat.get("id")
        places.append(
            {
                "source": "World Historical Gazetteer",
                "whgId": whg_id,
                "title": props.get("title"),
                "variants": (props.get("variants") or [])[:10],
                "countries": props.get("ccodes") or [],
                "featureClasses": props.get("fclasses") or [],
                "minmax": props.get("minmax"),
                "timespans": (props.get("timespans") or [])[:8],
                "latitude": lat,
                "longitude": lon,
                "uri": f"https://whgazetteer.org/places/{whg_id}/portal/" if whg_id else "",
            }
        )
    return places


def _handle_error(exc: Exception, context: str):
    if isinstance(exc, urllib.error.HTTPError):
        print(json.dumps({"error": f"{context} (HTTP {exc.code}): {exc.reason}"}, indent=2))
    else:
        print(json.dumps({"error": f"{context}: {exc}"}, indent=2))
    sys.exit(1)


def cmd_pleiades(args):
    if not args.place_id and not args.query:
        print(json.dumps({"error": "Provide either --place-id (e.g. 423025) or --query (e.g. Pompeii)"}, indent=2))
        sys.exit(1)

    if args.place_id:
        pid = str(args.place_id).strip()
        url = PLEIADES_PLACE_URL.format(place_id=urllib.parse.quote(pid))
        try:
            data = http_get_json(url)
            print(json.dumps(_parse_pleiades_place(data), indent=2))
            return
        except Exception as exc:
            _handle_error(exc, f"Pleiades place lookup failed for ID {pid}")

    # Search by query: try Pleiades search_rss first, enrich top matches with JSON coordinates,
    # and fall back gracefully to World Historical Gazetteer if RSS is unavailable or empty.
    places = []
    rss_error = None
    try:
        rss_url = f"{PLEIADES_SEARCH_RSS}?{urllib.parse.urlencode({'SearchableText': args.query, 'portal_type': 'Place'})}"
        xml_bytes = http_get_bytes(rss_url, accept="application/rss+xml, application/xml, text/xml")
        root = ET.fromstring(xml_bytes)
        # Handle RSS 1.0 (RDF) and RSS 2.0 items
        items = root.findall(".//{http://purl.org/rss/1.0/}item") or root.findall(".//item")
        limit = max(1, min(args.limit, 10))
        for item in items[:limit]:
            link_el = item.find("{http://purl.org/rss/1.0/}link")
            if link_el is None:
                link_el = item.find("link")
            title_el = item.find("{http://purl.org/rss/1.0/}title")
            if title_el is None:
                title_el = item.find("title")
            desc_el = item.find("{http://purl.org/rss/1.0/}description")
            if desc_el is None:
                desc_el = item.find("description")

            link = (link_el.text or "").strip() if link_el is not None else ""
            m = re.search(r"/places/(\d+)", link)
            if m and len(places) < 5:
                try:
                    pdata = http_get_json(PLEIADES_PLACE_URL.format(place_id=m.group(1)))
                    places.append(_parse_pleiades_place(pdata))
                    continue
                except Exception:
                    pass
            places.append(
                {
                    "source": "Pleiades",
                    "placeId": m.group(1) if m else None,
                    "title": (title_el.text or "").strip() if title_el is not None else "",
                    "description": (desc_el.text or "").strip() if desc_el is not None else "",
                    "latitude": None,
                    "longitude": None,
                    "uri": link,
                }
            )
    except Exception as exc:
        rss_error = str(exc)

    if not places:
        try:
            whg_places = _query_whg(args.query, limit=args.limit)
            print(
                json.dumps(
                    {
                        "query": args.query,
                        "source": "World Historical Gazetteer (Pleiades search fallback)",
                        "pleiadesNote": rss_error or "No direct Pleiades RSS matches returned",
                        "count": len(whg_places),
                        "places": whg_places,
                    },
                    indent=2,
                )
            )
            return
        except Exception as exc:
            _handle_error(exc, f"Pleiades search ({rss_error}) and WHG fallback both failed")

    print(
        json.dumps(
            {
                "query": args.query,
                "source": "Pleiades Ancient World Gazetteer",
                "count": len(places),
                "places": places,
            },
            indent=2,
        )
    )


def cmd_whg(args):
    try:
        places = _query_whg(args.name, country=args.country, fclasses=args.fclasses, limit=args.limit)
        print(
            json.dumps(
                {
                    "query": args.name,
                    "country": args.country.upper() if args.country else None,
                    "fclasses": args.fclasses.upper() if args.fclasses else None,
                    "count": len(places),
                    "places": places,
                },
                indent=2,
            )
        )
    except Exception as exc:
        _handle_error(exc, "World Historical Gazetteer query failed")


def _extract_wikidata_time(claims: dict, prop: str) -> str | None:
    vals = claims.get(prop) or []
    for v in vals:
        try:
            t = v["mainsnak"]["datavalue"]["value"]["time"]
            return t.lstrip("+").split("T")[0]
        except Exception:
            continue
    return None


def _extract_wikidata_coords(claims: dict) -> tuple[float | None, float | None]:
    for v in claims.get("P625") or []:
        try:
            val = v["mainsnak"]["datavalue"]["value"]
            return round(float(val["latitude"]), 6), round(float(val["longitude"]), 6)
        except Exception:
            continue
    return None, None


def cmd_resolve(args):
    search_params = {
        "action": "wbsearchentities",
        "search": args.name,
        "language": "en",
        "type": "item",
        "limit": str(max(args.limit, 8)),
        "format": "json",
    }
    resolved = []
    wd_error = None
    try:
        sdata = http_get_json(f"{WIKIDATA_API_URL}?{urllib.parse.urlencode(search_params)}")
        hits = sdata.get("search") or []
        qids = [h["id"] for h in hits if h.get("id")]
        if qids:
            ent_params = {
                "action": "wbgetentities",
                "ids": "|".join(qids[:10]),
                "props": "labels|descriptions|aliases|claims|sitelinks",
                "languages": "en",
                "sitefilter": "enwiki",
                "format": "json",
            }
            edata = http_get_json(f"{WIKIDATA_API_URL}?{urllib.parse.urlencode(ent_params)}")
            entities = edata.get("entities") or {}
            for qid in qids:
                ent = entities.get(qid) or {}
                claims = ent.get("claims") or {}
                lat, lon = _extract_wikidata_coords(claims)
                if lat is None or lon is None:
                    continue
                label = (ent.get("labels", {}).get("en") or {}).get("value", "")
                desc = (ent.get("descriptions", {}).get("en") or {}).get("value", "")
                aliases = [a.get("value") for a in (ent.get("aliases", {}).get("en") or [])[:8] if a.get("value")]
                enwiki = (ent.get("sitelinks", {}).get("enwiki") or {}).get("title", "")
                inception = _extract_wikidata_time(claims, "P571")
                dissolved = _extract_wikidata_time(claims, "P576")
                resolved.append(
                    {
                        "source": "Wikidata",
                        "wikidataId": qid,
                        "modernName": label,
                        "description": desc,
                        "aliases": aliases,
                        "inception": inception,
                        "dissolved": dissolved,
                        "latitude": lat,
                        "longitude": lon,
                        "wikipediaUrl": (
                            f"https://en.wikipedia.org/wiki/{urllib.parse.quote(enwiki.replace(' ', '_'))}"
                            if enwiki
                            else ""
                        ),
                        "wikidataUrl": f"https://www.wikidata.org/wiki/{qid}",
                    }
                )
                if len(resolved) >= args.limit:
                    break
    except Exception as exc:
        wd_error = str(exc)

    if not resolved:
        try:
            whg_places = _query_whg(args.name, limit=args.limit)
            resolved = [p for p in whg_places if p.get("latitude") is not None] or whg_places
        except Exception as exc:
            _handle_error(exc, f"Place resolution failed (Wikidata: {wd_error})")

    print(
        json.dumps(
            {
                "query": args.name,
                "referenceYear": args.year if args.year is not None else None,
                "count": len(resolved),
                "places": resolved[: args.limit],
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(
        description="Resolve ancient and historical place names via Pleiades, World Historical Gazetteer, and Wikidata."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pl = sub.add_parser("pleiades", help="Query Pleiades Gazetteer of the Ancient World by place ID or name")
    p_pl.add_argument("--place-id", default="", help="Pleiades numeric place ID (e.g., 423025 for Roma)")
    p_pl.add_argument("--query", default="", help="Ancient place name to search (e.g., Pompeii, Alexandria, Athens)")
    p_pl.add_argument("--limit", type=int, default=5, help="Max results for search queries (default: 5)")
    p_pl.set_defaults(func=cmd_pleiades)

    p_whg = sub.add_parser("whg", help="Search the World Historical Gazetteer index")
    p_whg.add_argument("--name", required=True, help="Historical or modern place name")
    p_whg.add_argument("--country", default="", help="Optional 2-letter ISO country code (e.g., IT, GR, US, DE)")
    p_whg.add_argument("--fclasses", default="", help="Optional GeoNames feature classes (e.g., P, A, H, T)")
    p_whg.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")
    p_whg.set_defaults(func=cmd_whg)

    p_res = sub.add_parser(
        "resolve",
        help="Resolve archaic/historical place names (e.g. Constantinople, New Amsterdam) to modern coordinates",
    )
    p_res.add_argument("--name", required=True, help="Historical place name to resolve")
    p_res.add_argument("--year", type=int, default=None, help="Optional historical context year (negative for BCE)")
    p_res.add_argument("--limit", type=int, default=5, help="Max resolved locations to return (default: 5)")
    p_res.set_defaults(func=cmd_resolve)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
