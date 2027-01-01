#!/usr/bin/env python3
"""
USGS 3DEP Elevation (EPQS) & USDA NRCS Soil Data Access (SSURGO) CLI for Nadia.
Keyless queries for point elevation, terrain elevation/slope profiles, and soil series taxonomy.
"""

import argparse
import json
import math
import sys
import urllib.parse
import urllib.request

EPQS_URL = "https://epqs.nationalmap.gov/v1/json"
SDA_URL = "https://SDMDataAccess.sc.egov.usda.gov/Tabular/post.rest"
USER_AGENT = "Nadia-Agent-TerrainSoils/1.0"
EARTH_RADIUS_M = 6371008.8


def http_get_json(url: str, timeout: int = 25) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_post_json(url: str, payload: dict, timeout: int = 30) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "User-Agent": USER_AGENT,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_epqs_point(lat: float, lon: float, units: str) -> dict:
    params = {
        "x": f"{lon:.6f}",
        "y": f"{lat:.6f}",
        "units": units,
        "wkid": "4326",
        "includeDate": "false",
    }
    url = f"{EPQS_URL}?{urllib.parse.urlencode(params)}"
    data = http_get_json(url)
    raw_val = data.get("value")
    if raw_val is None or str(raw_val).strip() == "" or float(raw_val) <= -999999:
        raise ValueError(f"No USGS 3DEP elevation data returned for ({lat}, {lon}); coordinate may be outside US coverage.")
    val = float(raw_val)
    if units == "Feet":
        elev_ft = val
        elev_m = val * 0.3048
    else:
        elev_m = val
        elev_ft = val / 0.3048
    return {
        "latitude": lat,
        "longitude": lon,
        "elevation": round(val, 2),
        "units": units,
        "elevation_meters": round(elev_m, 2),
        "elevation_feet": round(elev_ft, 2),
        "data_source": data.get("data_source") or data.get("dataSource"),
        "resolution": data.get("resolution"),
    }


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_M * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def interpolate_great_circle(lat1: float, lon1: float, lat2: float, lon2: float, frac: float):
    if frac <= 0.0:
        return lat1, lon1
    if frac >= 1.0:
        return lat2, lon2
    p1, l1 = math.radians(lat1), math.radians(lon1)
    p2, l2 = math.radians(lat2), math.radians(lon2)
    d = 2.0 * math.asin(
        min(
            1.0,
            math.sqrt(
                math.sin((p2 - p1) / 2.0) ** 2
                + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2.0) ** 2
            ),
        )
    )
    if d < 1e-12:
        return lat1, lon1
    a = math.sin((1.0 - frac) * d) / math.sin(d)
    b = math.sin(frac * d) / math.sin(d)
    x = a * math.cos(p1) * math.cos(l1) + b * math.cos(p2) * math.cos(l2)
    y = a * math.cos(p1) * math.sin(l1) + b * math.cos(p2) * math.sin(l2)
    z = a * math.sin(p1) + b * math.sin(p2)
    lat = math.degrees(math.atan2(z, math.sqrt(x * x + y * y)))
    lon = math.degrees(math.atan2(y, x))
    return lat, lon


def cmd_elevation(args):
    try:
        res = fetch_epqs_point(args.lat, args.lon, args.units)
        print(json.dumps(res, indent=2))
    except Exception as exc:
        print(json.dumps({"error": f"USGS EPQS elevation query failed: {exc}"}))
        sys.exit(1)


def cmd_profile(args):
    samples = max(2, min(args.samples, 50))
    try:
        points = []
        total_dist_m = 0.0
        elev_gain_m = 0.0
        elev_loss_m = 0.0
        max_slope_pct = 0.0

        prev_lat, prev_lon, prev_elev_m = None, None, None
        for i in range(samples):
            frac = i / (samples - 1)
            lat, lon = interpolate_great_circle(args.lat1, args.lon1, args.lat2, args.lon2, frac)
            ep = fetch_epqs_point(lat, lon, args.units)
            seg_dist_m = 0.0
            seg_grade_pct = 0.0
            if prev_lat is not None:
                seg_dist_m = haversine_m(prev_lat, prev_lon, lat, lon)
                total_dist_m += seg_dist_m
                dz = ep["elevation_meters"] - prev_elev_m
                if dz > 0:
                    elev_gain_m += dz
                else:
                    elev_loss_m += abs(dz)
                if seg_dist_m > 0.01:
                    seg_grade_pct = (dz / seg_dist_m) * 100.0
                    if abs(seg_grade_pct) > abs(max_slope_pct):
                        max_slope_pct = seg_grade_pct

            points.append(
                {
                    "index": i,
                    "latitude": round(lat, 6),
                    "longitude": round(lon, 6),
                    "distance_m": round(total_dist_m, 2),
                    "elevation_meters": ep["elevation_meters"],
                    "elevation_feet": ep["elevation_feet"],
                    "segment_grade_pct": round(seg_grade_pct, 2),
                }
            )
            prev_lat, prev_lon, prev_elev_m = lat, lon, ep["elevation_meters"]

        elevs_m = [p["elevation_meters"] for p in points]
        net_change_m = elevs_m[-1] - elevs_m[0]
        avg_grade_pct = (net_change_m / total_dist_m * 100.0) if total_dist_m > 0.01 else 0.0
        max_slope_deg = math.degrees(math.atan(abs(max_slope_pct) / 100.0))

        print(
            json.dumps(
                {
                    "units_requested": args.units,
                    "samples": samples,
                    "total_distance_m": round(total_dist_m, 2),
                    "total_distance_km": round(total_dist_m / 1000.0, 4),
                    "total_distance_mi": round(total_dist_m / 1609.344, 4),
                    "start_elevation_m": elevs_m[0],
                    "end_elevation_m": elevs_m[-1],
                    "min_elevation_m": min(elevs_m),
                    "max_elevation_m": max(elevs_m),
                    "elevation_gain_m": round(elev_gain_m, 2),
                    "elevation_loss_m": round(elev_loss_m, 2),
                    "net_elevation_change_m": round(net_change_m, 2),
                    "elevation_gain_ft": round(elev_gain_m / 0.3048, 2),
                    "elevation_loss_ft": round(elev_loss_m / 0.3048, 2),
                    "average_grade_pct": round(avg_grade_pct, 2),
                    "max_slope_pct": round(max_slope_pct, 2),
                    "max_slope_deg": round(max_slope_deg, 2),
                    "points": points,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"USGS EPQS terrain profile failed: {exc}"}))
        sys.exit(1)


def cmd_soil(args):
    # Validate numeric bounds before interpolating into WKT
    if not (-90.0 <= args.lat <= 90.0) or not (-180.0 <= args.lon <= 180.0):
        print(json.dumps({"error": "Latitude must be in [-90, 90] and longitude in [-180, 180]."}))
        sys.exit(1)

    wkt = f"POINT({args.lon:.6f} {args.lat:.6f})"
    sql = (
        "SELECT TOP 20 "
        "mu.mukey, mu.musym, mu.muname, mu.farmlndcl, "
        "c.cokey, c.compname, c.comppct_r, c.majcompflag, "
        "c.drainagecl, c.hydgrp, c.slope_l, c.slope_r, c.slope_h, "
        "c.taxclname, c.taxorder, c.taxsubgrp, c.geomdesc "
        "FROM mapunit AS mu "
        f"INNER JOIN SDA_Get_Mukey_from_intersection_with_WktWgs84('{wkt}') AS m "
        "ON mu.mukey = m.mukey "
        "LEFT OUTER JOIN component AS c ON mu.mukey = c.mukey "
        "ORDER BY c.comppct_r DESC"
    )
    try:
        data = http_post_json(SDA_URL, {"query": sql, "format": "JSON+COLUMNNAME"})
        table = data.get("Table", [])
        if not table or len(table) < 2:
            print(
                json.dumps(
                    {
                        "latitude": args.lat,
                        "longitude": args.lon,
                        "count": 0,
                        "soil_components": [],
                        "note": "No USDA NRCS SSURGO soil map unit found at this coordinate (may be water, urban unsurveyed, or outside US).",
                    },
                    indent=2,
                )
            )
            return

        headers = table[0]
        rows = []
        for raw_row in table[1 : args.limit + 1]:
            rec = dict(zip(headers, raw_row))
            rows.append(
                {
                    "mukey": rec.get("mukey"),
                    "musym": rec.get("musym"),
                    "map_unit_name": rec.get("muname"),
                    "farmland_class": rec.get("farmlndcl"),
                    "component_name": rec.get("compname"),
                    "component_pct": rec.get("comppct_r"),
                    "major_component": rec.get("majcompflag"),
                    "drainage_class": rec.get("drainagecl"),
                    "hydrologic_group": rec.get("hydgrp"),
                    "slope_low_pct": rec.get("slope_l"),
                    "slope_rep_pct": rec.get("slope_r"),
                    "slope_high_pct": rec.get("slope_h"),
                    "taxonomy": rec.get("taxclname"),
                    "taxonomic_order": rec.get("taxorder"),
                    "taxonomic_subgroup": rec.get("taxsubgrp"),
                    "geomorphic_desc": rec.get("geomdesc"),
                }
            )
        print(
            json.dumps(
                {
                    "latitude": args.lat,
                    "longitude": args.lon,
                    "count": len(rows),
                    "soil_components": rows,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"USDA NRCS Soil Data Access query failed: {exc}"}))
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Query USGS 3DEP Elevation (EPQS) and USDA NRCS Soils (SSURGO).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_el = sub.add_parser("elevation", help="Query point elevation from USGS EPQS")
    p_el.add_argument("--lat", type=float, required=True, help="Latitude (WGS84)")
    p_el.add_argument("--lon", type=float, required=True, help="Longitude (WGS84)")
    p_el.add_argument("--units", choices=["Feet", "Meters"], default="Meters", help="Elevation units (default: Meters)")
    p_el.set_defaults(func=cmd_elevation)

    p_prof = sub.add_parser("profile", help="Sample elevation profile and slope metrics along a transect")
    p_prof.add_argument("--lat1", type=float, required=True, help="Start latitude")
    p_prof.add_argument("--lon1", type=float, required=True, help="Start longitude")
    p_prof.add_argument("--lat2", type=float, required=True, help="End latitude")
    p_prof.add_argument("--lon2", type=float, required=True, help="End longitude")
    p_prof.add_argument("--samples", type=int, default=10, help="Number of sample points (2-50, default: 10)")
    p_prof.add_argument("--units", choices=["Feet", "Meters"], default="Meters", help="Elevation units (default: Meters)")
    p_prof.set_defaults(func=cmd_profile)

    p_soil = sub.add_parser("soil", help="Query USDA NRCS SSURGO soil series and taxonomy at lat/lon")
    p_soil.add_argument("--lat", type=float, required=True, help="Latitude (WGS84)")
    p_soil.add_argument("--lon", type=float, required=True, help="Longitude (WGS84)")
    p_soil.add_argument("--limit", type=int, default=10, help="Maximum soil components to return")
    p_soil.set_defaults(func=cmd_soil)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
