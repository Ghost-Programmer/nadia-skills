#!/usr/bin/env python3
"""
USGS Volcano Hazards Program (HANS) Monitor CLI for Nadia.
Keyless queries for elevated volcanoes, US volcano catalogs, volcano details, and activity notices.
"""

import argparse
import datetime
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

HANS_BASE_URL = "https://volcanoes.usgs.gov/hans-public/api"
USER_AGENT = "Nadia-Agent-VolcanoHazards/1.0"


def http_get_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def normalize_volcano(v: dict) -> dict:
    return {
        "vnum": v.get("vnum") or v.get("volcano_id"),
        "volcano_cd": v.get("volcano_cd"),
        "volcano_name": v.get("volcano_name") or v.get("volcanoName") or v.get("volcano_name_appended") or v.get("name"),
        "alert_level": v.get("alert_level") or v.get("alertLevel"),
        "color_code": v.get("color_code") or v.get("colorCode"),
        "observatory": v.get("obs_fullname") or v.get("obs_abbr") or v.get("observatory"),
        "region": v.get("region") or v.get("subregion") or v.get("state"),
        "latitude": v.get("latitude") if v.get("latitude") is not None else v.get("lat"),
        "longitude": v.get("longitude") if v.get("longitude") is not None else v.get("lon"),
        "elevation_m": v.get("elevation_meters") if v.get("elevation_meters") is not None else v.get("elevation"),
        "nvews_threat": v.get("nvews_threat") or v.get("threat"),
        "notice_url": v.get("notice_url") or v.get("volcano_url") or v.get("url"),
        "sent_utc": v.get("sent_utc") or v.get("sent_date_cap") or v.get("notice_sent_utc") or v.get("updated_utc"),
        "synopsis": v.get("synopsis"),
    }


def cmd_elevated(args):
    url = f"{HANS_BASE_URL}/volcano/getElevatedVolcanoes"
    try:
        raw = http_get_json(url)
        items = raw if isinstance(raw, list) else raw.get("volcanoes", raw.get("data", []))

        # Enrich with coordinates, elevation, region, and synopsis from getCapElevated & getUSVolcanoes
        meta_by_vnum = {}
        for enrich_endpoint in ("volcano/getUSVolcanoes", "volcano/getCapElevated"):
            try:
                eraw = http_get_json(f"{HANS_BASE_URL}/{enrich_endpoint}")
                if isinstance(eraw, list):
                    for rec in eraw:
                        if isinstance(rec, dict) and rec.get("vnum"):
                            vnum_k = str(rec["vnum"])
                            meta_by_vnum[vnum_k] = {**meta_by_vnum.get(vnum_k, {}), **rec}
            except Exception:
                pass

        volcanoes = []
        for v in items[: args.limit]:
            if not isinstance(v, dict):
                continue
            vnum_k = str(v.get("vnum") or "")
            merged = {**meta_by_vnum.get(vnum_k, {}), **v}
            volcanoes.append(normalize_volcano(merged))

        print(
            json.dumps(
                {
                    "count": len(volcanoes),
                    "total_elevated": len(items) if isinstance(items, list) else len(volcanoes),
                    "volcanoes": volcanoes,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"USGS HANS elevated volcanoes query failed: {exc}"}))
        sys.exit(1)


def cmd_list(args):
    endpoint = "getMonitoredVolcanoes" if args.monitored_only else "getUSVolcanoes"
    url = f"{HANS_BASE_URL}/volcano/{endpoint}"
    try:
        raw = http_get_json(url)
        items = raw if isinstance(raw, list) else raw.get("volcanoes", raw.get("data", []))
        filtered = []
        region_q = args.region.strip().lower()
        for v in items:
            if not isinstance(v, dict):
                continue
            norm = normalize_volcano(v)
            if region_q:
                haystack = " ".join(
                    str(x or "")
                    for x in [
                        norm.get("region"),
                        norm.get("observatory"),
                        v.get("obs_fullname"),
                        v.get("state"),
                        v.get("subregion"),
                    ]
                ).lower()
                if region_q not in haystack:
                    continue
            filtered.append(norm)
        results = filtered[: args.limit]
        print(
            json.dumps(
                {
                    "source": endpoint,
                    "region_filter": args.region or None,
                    "total_matches": len(filtered),
                    "count": len(results),
                    "volcanoes": results,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"USGS HANS volcano list query failed: {exc}"}))
        sys.exit(1)


def cmd_detail(args):
    query = args.volcano.strip()
    try:
        # First try direct lookup if user passed a numeric VNUM or short code
        direct_data = None
        if query.isdigit() or (len(query) <= 6 and " " not in query):
            try:
                direct_url = f"{HANS_BASE_URL}/volcano/getVolcano/{urllib.parse.quote(query)}"
                direct_data = http_get_json(direct_url)
            except urllib.error.HTTPError:
                direct_data = None

        if isinstance(direct_data, dict) and (direct_data.get("vnum") or direct_data.get("volcano_name")):
            print(
                json.dumps(
                    {
                        "query": query,
                        "volcano": normalize_volcano(direct_data),
                        "raw_details": direct_data,
                    },
                    indent=2,
                )
            )
            return

        # Fallback: search across getUSVolcanoes by name/code/vnum
        all_raw = http_get_json(f"{HANS_BASE_URL}/volcano/getUSVolcanoes")
        items = all_raw if isinstance(all_raw, list) else []
        needle = query.lower()
        matches = []
        for v in items:
            if not isinstance(v, dict):
                continue
            name = str(v.get("volcano_name") or "").lower()
            vnum = str(v.get("vnum") or "").lower()
            code = str(v.get("volcano_cd") or "").lower()
            if needle == name or needle == vnum or needle == code:
                matches.insert(0, v)
            elif needle in name or needle in vnum or needle in code:
                matches.append(v)

        if not matches:
            print(json.dumps({"error": f"No US volcano found matching '{query}'."}))
            sys.exit(1)

        best = matches[0]
        vnum = best.get("vnum")
        detail = best
        if vnum:
            try:
                fetched = http_get_json(f"{HANS_BASE_URL}/volcano/getVolcano/{urllib.parse.quote(str(vnum))}")
                if isinstance(fetched, dict) and fetched:
                    detail = {**best, **fetched}
            except Exception:
                pass

        print(
            json.dumps(
                {
                    "query": query,
                    "volcano": normalize_volcano(detail),
                    "other_matches": [m.get("volcano_name") for m in matches[1:6]],
                    "raw_details": detail,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"USGS HANS volcano detail query failed: {exc}"}))
        sys.exit(1)


def parse_notice_time(n: dict):
    for key in ("sent_utc", "sent_date_cap", "notice_sent_utc", "sent", "effective", "published"):
        val = n.get(key)
        if not val:
            continue
        s = str(val).strip().replace("Z", "+00:00")
        for fmt in (
            None,
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d",
        ):
            try:
                if fmt is None:
                    dt = datetime.datetime.fromisoformat(s)
                else:
                    dt = datetime.datetime.strptime(s[:19], fmt)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=datetime.timezone.utc)
                return dt
            except Exception:
                continue
    return None


def cmd_notices(args):
    now = datetime.datetime.now(datetime.timezone.utc)
    cutoff = now - datetime.timedelta(days=args.days)
    volcano_q = args.volcano.strip().lower()

    endpoints = [
        ("volcano/getCapElevated", f"{HANS_BASE_URL}/volcano/getCapElevated"),
        ("notice/getNotices", f"{HANS_BASE_URL}/notice/getNotices"),
        ("volcano/getElevatedVolcanoes", f"{HANS_BASE_URL}/volcano/getElevatedVolcanoes"),
    ]

    last_err = None
    for source_name, url in endpoints:
        try:
            raw = http_get_json(url)
            if isinstance(raw, dict) and raw.get("error"):
                last_err = raw.get("error")
                continue
            items = raw if isinstance(raw, list) else raw.get("notices", raw.get("data", []))
            if not isinstance(items, list):
                continue

            notices = []
            for item in items:
                if not isinstance(item, dict):
                    continue
                vname = (
                    item.get("volcano_name")
                    or item.get("volcanoName")
                    or item.get("volcano_name_appended")
                    or ""
                )
                vnum = str(item.get("vnum") or "")
                vcd = str(item.get("volcano_cd") or "")
                if volcano_q:
                    hay = f"{vname} {vnum} {vcd} {item.get('synopsis', '')} {item.get('mail_subject', '')}".lower()
                    if volcano_q not in hay:
                        continue
                dt = parse_notice_time(item)
                if dt is not None and dt < cutoff:
                    continue
                notices.append(
                    {
                        "notice_identifier": item.get("notice_identifier") or item.get("id"),
                        "notice_type": item.get("notice_type") or item.get("noticeTypeCd") or item.get("notice_type_cd"),
                        "subject": item.get("mail_subject") or item.get("headline"),
                        "volcano_name": vname,
                        "vnum": item.get("vnum"),
                        "observatory": item.get("obs_fullname") or item.get("obs_abbr"),
                        "alert_level": item.get("alert_level"),
                        "color_code": item.get("color_code"),
                        "latitude": item.get("latitude"),
                        "longitude": item.get("longitude"),
                        "sent_utc": item.get("sent_utc") or item.get("sent_date_cap") or item.get("notice_sent_utc") or item.get("sent"),
                        "notice_url": item.get("notice_url") or item.get("url"),
                        "summary": (item.get("synopsis") or item.get("headline") or item.get("description") or "")[:600],
                    }
                )

            print(
                json.dumps(
                    {
                        "source": source_name,
                        "days": args.days,
                        "volcano_filter": args.volcano or None,
                        "total_matches": len(notices),
                        "count": min(len(notices), args.limit),
                        "notices": notices[: args.limit],
                    },
                    indent=2,
                )
            )
            return
        except Exception as exc:
            last_err = exc
            continue

    print(json.dumps({"error": f"USGS HANS notices query failed across endpoints: {last_err}"}))
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Monitor active US volcanoes via USGS HANS API.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_el = sub.add_parser("elevated", help="List US volcanoes currently at elevated alert/color status")
    p_el.add_argument("--limit", type=int, default=50, help="Maximum volcanoes to return")
    p_el.set_defaults(func=cmd_elevated)

    p_list = sub.add_parser("list", help="List US or monitored volcanoes")
    p_list.add_argument("--monitored-only", action="store_true", help="Only return monitored volcanoes")
    p_list.add_argument("--region", default="", help="Filter by region/state/observatory substring")
    p_list.add_argument("--limit", type=int, default=50, help="Maximum volcanoes to return")
    p_list.set_defaults(func=cmd_list)

    p_det = sub.add_parser("detail", help="Get detailed information for a specific US volcano")
    p_det.add_argument("--volcano", required=True, help="Volcano name, code, or Smithsonian VNUM")
    p_det.set_defaults(func=cmd_detail)

    p_not = sub.add_parser("notices", help="Fetch recent USGS Volcanic Activity Notices")
    p_not.add_argument("--days", type=int, default=30, help="Lookback window in days")
    p_not.add_argument("--volcano", default="", help="Filter notices by volcano name, code, or VNUM")
    p_not.add_argument("--limit", type=int, default=20, help="Maximum notices to return")
    p_not.set_defaults(func=cmd_notices)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
