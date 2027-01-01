#!/usr/bin/env python3
"""
Scoutcraft Field Guide, Orienteering Math, NOAA Declination & EDGE Clinic CLI for Nadia.
Computes haversine distances, true/magnetic bearings, back azimuths, pace counts,
queries NOAA NCEI WMM magnetic declination, and builds EDGE instruction clinic plans.
Uses Python 3.10+ standard library only.
"""

import argparse
from datetime import date, datetime
import json
import math
import os
from pathlib import Path
import sys
import urllib.parse
import urllib.request

NOAA_DECLINATION_URL = "https://www.ngdc.noaa.gov/geomag-web/calculators/calculateDeclination"
USER_AGENT = "Nadia-Agent-ScoutcraftFieldGuide/1.0"
EARTH_RADIUS_KM = 6371.0088
KM_TO_MILES = 0.6213711922
FEET_PER_MILE = 5280.0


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


def fail(message: str, **extra) -> None:
    payload = {"error": message}
    payload.update(extra)
    print(json.dumps(payload, indent=2))
    sys.exit(1)


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def cardinal_direction(deg: float) -> str:
    dirs = [
        "N", "NNE", "NE", "ENE",
        "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW",
        "W", "WNW", "NW", "NNW",
    ]
    idx = int(((deg + 11.25) % 360.0) / 22.5)
    return dirs[idx % 16]


def cmd_bearing(args):
    lat1_r = math.radians(args.lat1)
    lon1_r = math.radians(args.lon1)
    lat2_r = math.radians(args.lat2)
    lon2_r = math.radians(args.lon2)

    dlat = lat2_r - lat1_r
    dlon = lon2_r - lon1_r

    a = math.sin(dlat / 2.0) ** 2 + math.cos(lat1_r) * math.cos(lat2_r) * (math.sin(dlon / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    dist_km = EARTH_RADIUS_KM * c
    dist_miles = dist_km * KM_TO_MILES
    dist_meters = dist_km * 1000.0
    dist_feet = dist_miles * FEET_PER_MILE

    y = math.sin(dlon) * math.cos(lat2_r)
    x = math.cos(lat1_r) * math.sin(lat2_r) - math.sin(lat1_r) * math.cos(lat2_r) * math.cos(dlon)
    true_bearing = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0

    # Convention: East declination is positive (+), West declination is negative (-)
    # Map (True) to Compass (Magnetic): East is Least (subtract), West is Best (add) -> True - Declination
    mag_bearing = (true_bearing - args.declination) % 360.0
    true_back_azimuth = (true_bearing + 180.0) % 360.0
    mag_back_azimuth = (mag_bearing + 180.0) % 360.0

    result = {
        "origin": {"lat": args.lat1, "lon": args.lon1},
        "destination": {"lat": args.lat2, "lon": args.lon2},
        "declination_deg": args.declination,
        "declination_convention": "East positive (+), West negative (-); Magnetic = (True - Declination) mod 360",
        "distance": {
            "miles": round(dist_miles, 3),
            "kilometers": round(dist_km, 3),
            "feet": round(dist_feet, 1),
            "meters": round(dist_meters, 1),
        },
        "bearings": {
            "true_bearing_deg": round(true_bearing, 1),
            "true_cardinal": cardinal_direction(true_bearing),
            "magnetic_bearing_deg": round(mag_bearing, 1),
            "magnetic_cardinal": cardinal_direction(mag_bearing),
            "true_back_azimuth_deg": round(true_back_azimuth, 1),
            "magnetic_back_azimuth_deg": round(mag_back_azimuth, 1),
        },
    }
    print(json.dumps(result, indent=2))


def cmd_declination(args):
    api_key = load_nadia_property("nadia.prop.noaa.geomagApiKey", "NOAA_GEOMAG_API_KEY")
    if not api_key:
        fail(
            "Missing required property nadia.prop.noaa.geomagApiKey in ~/.nadia/nadia.properties "
            "(or NOAA_GEOMAG_API_KEY env var). Request a free NOAA NCEI Geomagnetism API key at "
            "https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml.",
            property="nadia.prop.noaa.geomagApiKey",
        )

    target_date = date.today()
    if args.date:
        try:
            target_date = datetime.strptime(args.date.strip(), "%Y-%m-%d").date()
        except ValueError:
            fail(f"Invalid --date '{args.date}'. Expected YYYY-MM-DD.")

    params = {
        "lat1": str(args.lat),
        "lon1": str(args.lon),
        "key": api_key,
        "model": "WMM",
        "startYear": str(target_date.year),
        "startMonth": str(target_date.month),
        "startDay": str(target_date.day),
        "resultFormat": "json",
    }
    url = f"{NOAA_DECLINATION_URL}?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url)
        results = data.get("result", [])
        if not results:
            fail("NOAA WMM API returned no declination results.", raw=data)
        first = results[0]
        decl = float(first.get("declination", 0.0))
        direction = "East" if decl >= 0 else "West"
        print(
            json.dumps(
                {
                    "latitude": args.lat,
                    "longitude": args.lon,
                    "date": target_date.isoformat(),
                    "model": data.get("model", "WMM"),
                    "declination_deg": round(decl, 3),
                    "direction": direction,
                    "human_readable": f"{abs(decl):.2f}° {direction}",
                    "uncertainty_deg": first.get("declination_uncertainty"),
                    "annual_change_deg_per_year": first.get("declination_sv"),
                    "compass_adjustment_tip": (
                        f"Subtract {abs(decl):.1f}° from True Map Bearing (East is Least)."
                        if decl >= 0
                        else f"Add {abs(decl):.1f}° to True Map Bearing (West is Best)."
                    ),
                },
                indent=2,
            )
        )
    except Exception as exc:
        fail(f"NOAA NCEI magnetic declination query failed: {exc}")


def cmd_pace_count(args):
    paces_per_100ft = args.paces_per_100ft
    if paces_per_100ft <= 0:
        fail("--paces-per-100ft must be greater than 0.")

    feet_per_pace = 100.0 / paces_per_100ft
    paces_per_mile = (FEET_PER_MILE / 100.0) * paces_per_100ft

    payload = {
        "calibration": {
            "paces_per_100ft": paces_per_100ft,
            "feet_per_pace": round(feet_per_pace, 2),
            "meters_per_pace": round(feet_per_pace * 0.3048, 2),
            "paces_per_mile": round(paces_per_mile, 1),
            "single_steps_per_100ft": round(paces_per_100ft * 2, 1),
        }
    }

    if args.target_miles is not None:
        if args.target_miles < 0:
            fail("--target-miles must be non-negative.")
        target_ft = args.target_miles * FEET_PER_MILE
        needed_paces = (target_ft / 100.0) * paces_per_100ft
        payload["target_distance_conversion"] = {
            "target_miles": args.target_miles,
            "target_feet": round(target_ft, 1),
            "target_meters": round(target_ft * 0.3048, 1),
            "expected_paces": round(needed_paces, 1),
            "expected_single_steps": round(needed_paces * 2, 1),
        }

    if args.measured_paces is not None:
        if args.measured_paces < 0:
            fail("--measured-paces must be non-negative.")
        measured_ft = (args.measured_paces / paces_per_100ft) * 100.0
        measured_miles = measured_ft / FEET_PER_MILE
        payload["measured_paces_conversion"] = {
            "measured_paces": args.measured_paces,
            "distance_feet": round(measured_ft, 1),
            "distance_meters": round(measured_ft * 0.3048, 1),
            "distance_miles": round(measured_miles, 3),
        }

    if args.target_miles is None and args.measured_paces is None:
        payload["first_class_1_mile_reference"] = {
            "quarter_mile_paces": round(paces_per_mile * 0.25, 1),
            "half_mile_paces": round(paces_per_mile * 0.5, 1),
            "one_mile_paces": round(paces_per_mile, 1),
        }

    print(json.dumps(payload, indent=2))


CLINIC_TOPICS = {
    "knots": {
        "title": "Essential Scouting Knots Clinic",
        "rank_alignment": ["Scout Req 4a", "Tenderfoot Req 3a-3c", "First Class Req 3b"],
        "supplies": ["6-foot practice ropes (1 per scout)", "Poles/chairs for hitching", "Knot reference cards"],
        "safety_checks": ["No rope snapping or horseplay around neck/face."],
        "explain": "Explain why each knot is chosen for its job (joining equal ropes, adjustable tension, non-slipping rescue loop).",
        "demonstrate": "Slowly tie Square Knot, Two Half-Hitches, Taut-Line Hitch, and Bowline from the learner's viewing angle.",
        "guide": "Pair youth instructors with learners to tie each knot 3 times with coaching and immediate gentle correction.",
        "enable": "Run a patrol knot relay or blindfolded knot check where each scout ties and explains a real campout use case.",
    },
    "lashings": {
        "title": "Pioneering Lashings & Camp Gadgets Clinic",
        "rank_alignment": ["First Class Req 3a-3d", "Pioneering Merit Badge"],
        "supplies": ["4–6 ft bamboo/wood spars", "15-ft sisal or manila lashing ropes", "Reference diagrams"],
        "safety_checks": ["Watch spar ends when carrying; keep feet clear of dropped poles; test structures before loading."],
        "explain": "Cover when to use Square (90°), Shear (A-frame), and Diagonal (X-brace) lashings plus the role of frapping turns.",
        "demonstrate": "Build a clean Square Lashing starting with a Clove Hitch, 3 tight wraps, 2 tight fraps, and ending Clove Hitch.",
        "guide": "Have pairs lash a mini camp tripod or flagpole base while instructors check wrap tension and clove hitches.",
        "enable": "Challenge each patrol to build a useful freestanding camp gadget (washstand or towel rack) without help.",
    },
    "compass": {
        "title": "Map, Compass & Orienteering Clinic",
        "rank_alignment": ["Second Class Req 3a-3d", "First Class Req 4a-4b", "Orienteering Merit Badge"],
        "supplies": ["Baseplate compasses", "Local USGS topographic maps", "100-ft measuring tape", "5 numbered course markers"],
        "safety_checks": ["Keep metal belt buckles/phones away from compasses; use buddy pairs on outdoor legs."],
        "explain": "Introduce compass parts, True vs. Magnetic North, declination ('East is Least, West is Best'), and pace counts.",
        "demonstrate": "Show how to dial a bearing, put 'Red in the Shed', pick a landmark, and shoot a back azimuth.",
        "guide": "Walk scouts through calibrating their 100-ft pace count and shooting a short 3-leg triangle course.",
        "enable": "Send buddy pairs through a 5-point mini orienteering course and verify accuracy on return.",
    },
    "fire": {
        "title": "Firem'n Chit & Safe Campfire Building Clinic",
        "rank_alignment": ["Second Class Req 2a-2d", "Camping Merit Badge"],
        "supplies": ["Tinder, kindling, fuelwood bundles", "Matches/ferro rods", "Water bucket & shovel", "Metal fire pan or ring"],
        "safety_checks": ["Verify no local burn ban; clear 10-ft radius; water bucket staged BEFORE lighting; cold-out check mandatory."],
        "explain": "Review Firem'n Chit rules, fire triangle (heat, fuel, oxygen), and Leave No Trace fire site selection.",
        "demonstrate": "Build and light a clean Teepee or Log Cabin lay with tinder/kindling staging, then demonstrate proper cold-out extinguishing.",
        "guide": "Supervise scouts building their own tinder/kindling lays and lighting under direct adult/senior-scout watch.",
        "enable": "Have each scout light a small cooking/warming lay, maintain it safely, and pass the hand-over-ash cold-out inspection.",
    },
    "first-aid": {
        "title": "First Aid & Hurry Cases Triage Clinic",
        "rank_alignment": ["Tenderfoot Req 4", "Second Class Req 6", "First Class Req 7", "First Aid Merit Badge"],
        "supplies": ["Triangular bandages/cravats", "Gauze pads & roller bandages", "SAM splints", "Nitrile gloves", "Scenario cards"],
        "safety_checks": ["Enforce BSI/gloves and scene safety first on every scenario; never tighten real tourniquets on healthy limbs."],
        "explain": "Review Scene Safety, BSI, the 4 Hurry Cases, RICE, shock treatment, and environmental heat/cold red flags.",
        "demonstrate": "Demonstrate direct pressure bandaging, arm sling/swathe, and splinting an immobilized ankle/forearm.",
        "guide": "Walk buddy pairs through hands-on bandaging and splinting with instructor feedback on circulation checks.",
        "enable": "Run timed realistic patrol first-aid scenarios where scouts triage, treat, and call simulated EMS.",
    },
    "lnt": {
        "title": "Leave No Trace & Outdoor Ethics Clinic",
        "rank_alignment": ["Scout Req 1e", "Tenderfoot Req 1c", "Second Class Req 1b", "First Class Req 1b"],
        "supplies": ["7 Principles cards", "Trowel & toilet paper demo kit", "3-pot dishwashing demo", "Bear-bag & cord"],
        "safety_checks": ["Highlight safe food storage in wildlife habitat and proper sanitation distance (>=200 ft from water)."],
        "explain": "Connect the Outdoor Code to all 7 Leave No Trace Principles with real troop campout examples.",
        "demonstrate": "Demonstrate proper cathole depth (6-8 in), 3-pot dishwashing greywater straining, and a PCT bear hang.",
        "guide": "Have patrols audit a mock campsite containing 8 intentional LNT mistakes and propose fixes.",
        "enable": "Have each patrol draft a 5-point LNT commitment for the upcoming troop campout.",
    },
}


def cmd_clinic_plan(args):
    topic = CLINIC_TOPICS[args.topic]
    total = max(15, args.duration_min)
    # Allocate EDGE phases: Explain ~15%, Demonstrate ~20%, Guide ~35%, Enable ~30%
    t_explain = max(3, round(total * 0.15))
    t_demo = max(3, round(total * 0.20))
    t_guide = max(5, round(total * 0.35))
    t_enable = max(4, total - (t_explain + t_demo + t_guide))

    result = {
        "topic": args.topic,
        "title": topic["title"],
        "duration_minutes": total,
        "rank_alignment": topic["rank_alignment"],
        "supplies_needed": topic["supplies"],
        "safety_checks": topic["safety_checks"],
        "edge_schedule": [
            {"phase": "E — Explain", "minutes": t_explain, "activity": topic["explain"]},
            {"phase": "D — Demonstrate", "minutes": t_demo, "activity": topic["demonstrate"]},
            {"phase": "G — Guide", "minutes": t_guide, "activity": topic["guide"]},
            {"phase": "E — Enable", "minutes": t_enable, "activity": topic["enable"]},
        ],
    }
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="Scoutcraft Field Guide, Orienteering Math, NOAA Declination & EDGE Clinic CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_bear = sub.add_parser("bearing", help="Compute haversine distance, true/magnetic bearing, and back azimuth")
    p_bear.add_argument("--lat1", type=float, required=True, help="Origin latitude")
    p_bear.add_argument("--lon1", type=float, required=True, help="Origin longitude")
    p_bear.add_argument("--lat2", type=float, required=True, help="Destination latitude")
    p_bear.add_argument("--lon2", type=float, required=True, help="Destination longitude")
    p_bear.add_argument("--declination", type=float, default=0.0, help="Magnetic declination in degrees (East +, West -)")
    p_bear.set_defaults(func=cmd_bearing)

    p_decl = sub.add_parser("declination", help="Query NOAA NCEI WMM API for magnetic declination")
    p_decl.add_argument("--lat", type=float, required=True, help="Latitude")
    p_decl.add_argument("--lon", type=float, required=True, help="Longitude")
    p_decl.add_argument("--date", default="", help="Date (YYYY-MM-DD; defaults to today)")
    p_decl.set_defaults(func=cmd_declination)

    p_pace = sub.add_parser("pace-count", help="Convert pace counts to distance/steps for orienteering")
    p_pace.add_argument("--paces-per-100ft", type=float, required=True, help="Scout double-step paces per 100 feet")
    p_pace.add_argument("--target-miles", type=float, default=None, help="Target distance in miles to convert to paces")
    p_pace.add_argument("--measured-paces", type=float, default=None, help="Measured paces to convert to distance")
    p_pace.set_defaults(func=cmd_pace_count)

    p_clinic = sub.add_parser("clinic-plan", help="Generate an EDGE-method troop instruction station plan")
    p_clinic.add_argument(
        "--topic",
        required=True,
        choices=["knots", "lashings", "compass", "fire", "first-aid", "lnt"],
        help="Scoutcraft skill topic",
    )
    p_clinic.add_argument("--duration-min", type=int, default=30, help="Clinic duration in minutes (default 30)")
    p_clinic.set_defaults(func=cmd_clinic_plan)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
