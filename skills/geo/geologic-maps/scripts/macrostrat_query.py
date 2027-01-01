#!/usr/bin/env python3
"""
Macrostrat API v2 Geologic Maps & Stratigraphy CLI for Nadia.
Keyless queries for surface bedrock geology, stratigraphic columns, strat names, and lithologies.
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request

MACROSTRAT_BASE_URL = "https://macrostrat.org/api/v2"
USER_AGENT = "Nadia-Agent-GeologicMaps/1.0"


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_data(payload: dict) -> list:
    if isinstance(payload, dict):
        success = payload.get("success")
        if isinstance(success, dict):
            data = success.get("data", [])
            return data if isinstance(data, list) else [data]
        data = payload.get("data")
        if isinstance(data, list):
            return data
    return []


def format_liths(raw_liths) -> list:
    if not isinstance(raw_liths, list):
        return []
    out = []
    for item in raw_liths:
        if isinstance(item, dict):
            name = item.get("name") or item.get("lith")
            if name:
                out.append(
                    {
                        "name": name,
                        "type": item.get("type") or item.get("lith_type"),
                        "class": item.get("class") or item.get("lith_class"),
                        "prop": item.get("prop"),
                    }
                )
        elif item:
            out.append(str(item))
    return out


def cmd_point(args):
    params = {
        "lat": str(args.lat),
        "lng": str(args.lon),
        "response": "long",
    }
    url = f"{MACROSTRAT_BASE_URL}/geologic_units/map?{urllib.parse.urlencode(params)}"
    try:
        payload = http_get_json(url)
        rows = extract_data(payload)
        units = []
        for row in rows:
            t_int = row.get("t_int") if isinstance(row.get("t_int"), dict) else {}
            b_int = row.get("b_int") if isinstance(row.get("b_int"), dict) else {}
            units.append(
                {
                    "map_id": row.get("map_id"),
                    "source_id": row.get("source_id"),
                    "name": row.get("name"),
                    "strat_name": row.get("strat_name"),
                    "lith": row.get("lith"),
                    "lithologies": format_liths(row.get("liths")),
                    "age": row.get("age"),
                    "best_int_name": row.get("best_int_name"),
                    "t_int_name": t_int.get("int_name") or row.get("t_int_name"),
                    "b_int_name": b_int.get("int_name") or row.get("b_int_name"),
                    "t_age_ma": row.get("t_age"),
                    "b_age_ma": row.get("b_age"),
                    "color": row.get("color"),
                    "descrip": row.get("descrip"),
                    "comments": row.get("comments"),
                    "macro_units": row.get("macro_units", []),
                }
            )
        print(
            json.dumps(
                {
                    "latitude": args.lat,
                    "longitude": args.lon,
                    "count": len(units),
                    "geologic_units": units,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Macrostrat point query failed: {exc}"}))
        sys.exit(1)


def cmd_column(args):
    params = {
        "lat": str(args.lat),
        "lng": str(args.lon),
        "response": "long",
    }
    col_url = f"{MACROSTRAT_BASE_URL}/columns?{urllib.parse.urlencode(params)}"
    units_url = f"{MACROSTRAT_BASE_URL}/units?{urllib.parse.urlencode(params)}"
    try:
        col_rows = extract_data(http_get_json(col_url))
        unit_rows = extract_data(http_get_json(units_url))

        columns = []
        for col in col_rows:
            columns.append(
                {
                    "col_id": col.get("col_id"),
                    "col_name": col.get("col_name"),
                    "col_group": col.get("col_group"),
                    "col_area_km2": col.get("col_area"),
                    "latitude": col.get("lat"),
                    "longitude": col.get("lng"),
                    "max_thick_m": col.get("max_thick"),
                    "min_thick_m": col.get("min_thick"),
                    "t_age_ma": col.get("t_age"),
                    "b_age_ma": col.get("b_age"),
                    "t_units": col.get("t_units"),
                    "pbdb_collections": col.get("pbdb_collections"),
                }
            )

        unit_rows_sorted = sorted(
            unit_rows,
            key=lambda u: (u.get("t_age") if u.get("t_age") is not None else 99999.0),
        )
        units = []
        for u in unit_rows_sorted[: args.limit]:
            units.append(
                {
                    "unit_id": u.get("unit_id"),
                    "col_id": u.get("col_id"),
                    "unit_name": u.get("unit_name"),
                    "strat_name_long": u.get("strat_name_long"),
                    "t_int_name": u.get("t_int_name"),
                    "b_int_name": u.get("b_int_name"),
                    "t_age_ma": u.get("t_age"),
                    "b_age_ma": u.get("b_age"),
                    "min_thick_m": u.get("min_thick"),
                    "max_thick_m": u.get("max_thick"),
                    "lith": format_liths(u.get("lith")),
                    "environ": [
                        e.get("name") if isinstance(e, dict) else str(e)
                        for e in (u.get("environ") or [])
                    ],
                    "color": u.get("color"),
                    "pbdb_collections": u.get("pbdb_collections"),
                }
            )

        print(
            json.dumps(
                {
                    "latitude": args.lat,
                    "longitude": args.lon,
                    "column_count": len(columns),
                    "columns": columns,
                    "total_units": len(unit_rows),
                    "returned_units": len(units),
                    "units": units,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Macrostrat column query failed: {exc}"}))
        sys.exit(1)


def cmd_unit(args):
    params = {"strat_name_like": args.name}
    url = f"{MACROSTRAT_BASE_URL}/defs/strat_names?{urllib.parse.urlencode(params)}"
    try:
        rows = extract_data(http_get_json(url))
        results = []
        for r in rows[: args.limit]:
            results.append(
                {
                    "strat_name_id": r.get("strat_name_id"),
                    "strat_name": r.get("strat_name"),
                    "strat_name_long": r.get("strat_name_long"),
                    "rank": r.get("rank"),
                    "bed": r.get("bed"),
                    "mbr": r.get("mbr"),
                    "fm": r.get("fm"),
                    "gp": r.get("gp"),
                    "sgp": r.get("sgp"),
                    "t_age_ma": r.get("t_age"),
                    "b_age_ma": r.get("b_age"),
                    "t_units": r.get("t_units"),
                    "ref_id": r.get("ref_id"),
                }
            )
        print(
            json.dumps(
                {
                    "query": args.name,
                    "total_matches": len(rows),
                    "count": len(results),
                    "strat_names": results,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Macrostrat unit lookup failed: {exc}"}))
        sys.exit(1)


def cmd_lithology(args):
    params = {"lith_like": args.name}
    url = f"{MACROSTRAT_BASE_URL}/defs/lithologies?{urllib.parse.urlencode(params)}"
    try:
        rows = extract_data(http_get_json(url))
        if not rows:
            # Fallback to full dictionary substring filter in case API requires exact lith_like token
            all_rows = extract_data(http_get_json(f"{MACROSTRAT_BASE_URL}/defs/lithologies?all"))
            needle = args.name.strip().lower()
            rows = [
                r
                for r in all_rows
                if needle in str(r.get("name", "")).lower()
                or needle in str(r.get("type", "")).lower()
                or needle in str(r.get("group", "")).lower()
                or needle in str(r.get("class", "")).lower()
            ]
        results = []
        for r in rows[: args.limit]:
            results.append(
                {
                    "lith_id": r.get("lith_id"),
                    "name": r.get("name"),
                    "type": r.get("type"),
                    "group": r.get("group"),
                    "class": r.get("class"),
                    "color": r.get("color"),
                    "t_units": r.get("t_units"),
                }
            )
        print(
            json.dumps(
                {
                    "query": args.name,
                    "count": len(results),
                    "lithologies": results,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Macrostrat lithology query failed: {exc}"}))
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Query Macrostrat API v2 for geologic maps and stratigraphy.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_point = sub.add_parser("point", help="Query surface bedrock geology at lat/lon")
    p_point.add_argument("--lat", type=float, required=True, help="Latitude (WGS84)")
    p_point.add_argument("--lon", type=float, required=True, help="Longitude (WGS84)")
    p_point.set_defaults(func=cmd_point)

    p_col = sub.add_parser("column", help="Query local stratigraphic column and rock units at lat/lon")
    p_col.add_argument("--lat", type=float, required=True, help="Latitude (WGS84)")
    p_col.add_argument("--lon", type=float, required=True, help="Longitude (WGS84)")
    p_col.add_argument("--limit", type=int, default=25, help="Maximum rock units to return")
    p_col.set_defaults(func=cmd_column)

    p_unit = sub.add_parser("unit", help="Search Macrostrat stratigraphic lexicon definitions")
    p_unit.add_argument("--name", required=True, help="Formation or stratigraphic unit name (partial match)")
    p_unit.add_argument("--limit", type=int, default=20, help="Maximum results to return")
    p_unit.set_defaults(func=cmd_unit)

    p_lith = sub.add_parser("lithology", help="Search Macrostrat lithology definitions")
    p_lith.add_argument("--name", required=True, help="Lithology name or class (e.g., limestone, basalt)")
    p_lith.add_argument("--limit", type=int, default=25, help="Maximum lithologies to return")
    p_lith.set_defaults(func=cmd_lithology)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
