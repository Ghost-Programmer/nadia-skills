#!/usr/bin/env python3
"""
Paleobiology Database (PBDB) API v1.2 CLI for Nadia.
Keyless queries for fossil occurrences, taxonomic profiles, fossiliferous strata, and time intervals.
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request

PBDB_BASE_URL = "https://paleobiodb.org/data1.2"
USER_AGENT = "Nadia-Agent-FossilsPaleobiology/1.0"


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def cmd_occurrences(args):
    params = {
        "show": "coords,strat,loc,phylo",
        "limit": str(args.limit),
    }
    has_filter = False
    if args.taxon:
        params["base_name"] = args.taxon
        has_filter = True
    if args.interval:
        params["interval"] = args.interval
        has_filter = True
    if args.state:
        params["state"] = args.state
        has_filter = True
    if args.country:
        params["cc"] = args.country.upper()
        has_filter = True
    if args.lat is not None and args.lon is not None:
        r = abs(args.radius_deg)
        params["latmin"] = f"{max(-90.0, args.lat - r):.4f}"
        params["latmax"] = f"{min(90.0, args.lat + r):.4f}"
        params["lngmin"] = f"{max(-180.0, args.lon - r):.4f}"
        params["lngmax"] = f"{min(180.0, args.lon + r):.4f}"
        has_filter = True

    if not has_filter:
        print(
            json.dumps(
                {
                    "error": "Provide at least one filter: --taxon, --interval, --state, --country, or --lat/--lon."
                }
            )
        )
        sys.exit(1)

    url = f"{PBDB_BASE_URL}/occs/list.json?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        records = data.get("records", [])
        occs = []
        for r in records:
            occs.append(
                {
                    "occurrence_no": r.get("oid"),
                    "collection_no": r.get("cid"),
                    "taxon_name": r.get("tna"),
                    "accepted_name": r.get("tna"),
                    "rank": r.get("rnk"),
                    "phylum": r.get("phl"),
                    "class": r.get("cll"),
                    "order": r.get("odl"),
                    "family": r.get("fml"),
                    "early_interval": r.get("oei"),
                    "late_interval": r.get("oli"),
                    "max_ma": r.get("eag"),
                    "min_ma": r.get("lag"),
                    "formation": r.get("sfm"),
                    "group": r.get("sgr"),
                    "member": r.get("smb"),
                    "lithology": r.get("lth"),
                    "country_code": r.get("cc2"),
                    "state": r.get("stp"),
                    "county": r.get("cny"),
                    "latitude": r.get("lat"),
                    "longitude": r.get("lng"),
                }
            )
        print(
            json.dumps(
                {
                    "count": len(occs),
                    "occurrences": occs,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"PBDB occurrences query failed: {exc}"}))
        sys.exit(1)


def cmd_taxon(args):
    params = {
        "name": args.name,
        "show": "full,size,ecospace",
    }
    url = f"{PBDB_BASE_URL}/taxa/list.json?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        records = data.get("records", [])
        taxa = []
        for r in records:
            taxa.append(
                {
                    "taxon_no": r.get("oid"),
                    "name": r.get("nam"),
                    "rank": r.get("rnk"),
                    "is_extant": r.get("ext"),
                    "occurrences": r.get("noc"),
                    "first_appearance_max_ma": r.get("fea"),
                    "first_appearance_min_ma": r.get("fla"),
                    "last_appearance_max_ma": r.get("lea"),
                    "last_appearance_min_ma": r.get("lla"),
                    "early_interval": r.get("tei"),
                    "late_interval": r.get("tli"),
                    "phylum": r.get("phl"),
                    "class": r.get("cll"),
                    "order": r.get("odl"),
                    "family": r.get("fml"),
                    "environment": r.get("jev"),
                    "motility": r.get("jmo"),
                    "life_habit": r.get("jlh"),
                    "diet": r.get("jdi"),
                    "composition": r.get("jco"),
                    "attribution": r.get("att"),
                }
            )
        print(
            json.dumps(
                {
                    "query": args.name,
                    "count": len(taxa),
                    "taxa": taxa,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"PBDB taxon query failed: {exc}"}))
        sys.exit(1)


def cmd_strata(args):
    params = {"limit": str(args.limit)}
    if args.name:
        params["name"] = args.name
    if args.state:
        params["state"] = args.state
    if not args.name and not args.state:
        print(json.dumps({"error": "Provide at least --name or --state for strata query."}))
        sys.exit(1)

    url = f"{PBDB_BASE_URL}/strata/list.json?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        records = data.get("records", [])
        strata = []
        for r in records[: args.limit]:
            strata.append(
                {
                    "name": r.get("nam"),
                    "rank": r.get("rnk"),
                    "country_code": r.get("cc2"),
                    "state": r.get("stp"),
                    "early_interval": r.get("oei"),
                    "late_interval": r.get("oli"),
                    "max_ma": r.get("eag"),
                    "min_ma": r.get("lag"),
                    "collections": r.get("nco"),
                    "occurrences": r.get("noc"),
                }
            )
        print(
            json.dumps(
                {
                    "count": len(strata),
                    "strata": strata,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"PBDB strata query failed: {exc}"}))
        sys.exit(1)


def cmd_intervals(args):
    params = {}
    if args.scale:
        params["scale"] = args.scale
    url = f"{PBDB_BASE_URL}/intervals/list.json?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        records = data.get("records", [])
        needle = args.name.strip().lower()
        intervals = []
        for r in records:
            name = r.get("nam") or ""
            if needle and needle not in name.lower():
                continue
            intervals.append(
                {
                    "interval_no": r.get("oid"),
                    "name": name,
                    "abbreviation": r.get("abr"),
                    "level": r.get("lvl"),
                    "max_ma": r.get("eag"),
                    "min_ma": r.get("lag"),
                    "color": r.get("col"),
                    "parent_no": r.get("pid"),
                }
            )
        print(
            json.dumps(
                {
                    "scale": args.scale,
                    "name_filter": args.name or None,
                    "total_matches": len(intervals),
                    "count": min(len(intervals), args.limit),
                    "intervals": intervals[: args.limit],
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"PBDB intervals query failed: {exc}"}))
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Query the Paleobiology Database (PBDB) API v1.2.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_occ = sub.add_parser("occurrences", help="Query fossil occurrences")
    p_occ.add_argument("--taxon", default="", help="Taxon name (e.g., Trilobita, Dinosauria)")
    p_occ.add_argument("--interval", default="", help="Geologic time interval (e.g., Cretaceous, Devonian)")
    p_occ.add_argument("--state", default="", help="State/province name or code (e.g., Utah, UT)")
    p_occ.add_argument("--country", default="", help="Two-letter ISO country code (e.g., US, CA, GB)")
    p_occ.add_argument("--lat", type=float, default=None, help="Center latitude for bounding-box search")
    p_occ.add_argument("--lon", type=float, default=None, help="Center longitude for bounding-box search")
    p_occ.add_argument("--radius-deg", type=float, default=1.0, help="Half-width of bounding box in degrees")
    p_occ.add_argument("--limit", type=int, default=25, help="Maximum occurrences to return")
    p_occ.set_defaults(func=cmd_occurrences)

    p_tax = sub.add_parser("taxon", help="Look up taxonomic profile and paleoecology")
    p_tax.add_argument("--name", required=True, help="Taxon name (e.g., Tyrannosaurus, Ammonitida)")
    p_tax.set_defaults(func=cmd_taxon)

    p_str = sub.add_parser("strata", help="Look up fossiliferous formations and strata")
    p_str.add_argument("--name", default="", help="Formation or stratum name (e.g., Morrison)")
    p_str.add_argument("--state", default="", help="State/province (e.g., UT, Montana)")
    p_str.add_argument("--limit", type=int, default=25, help="Maximum strata to return")
    p_str.set_defaults(func=cmd_strata)

    p_int = sub.add_parser("intervals", help="Query PBDB geologic time intervals")
    p_int.add_argument("--scale", default="1", help="Time scale ID (default: 1 = International Chronostratigraphic Chart)")
    p_int.add_argument("--name", default="", help="Optional interval name substring filter")
    p_int.add_argument("--limit", type=int, default=50, help="Maximum intervals to return")
    p_int.set_defaults(func=cmd_intervals)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
