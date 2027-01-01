#!/usr/bin/env python3
"""
Scouting Safety & Guide to Safe Scouting CLI for Nadia.
Runs SAFE & YPT compliance audits, computes NOAA Heat Index and Wind Chill
hazardous weather tiers, and checks 12-month AHMR medical record expirations.
Uses Python 3.10+ standard library only.
"""

import argparse
import calendar
import csv
from datetime import date, datetime
import json
import math
import os
from pathlib import Path
import sys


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


def parse_iso_date(value: str, field_name: str) -> date:
    cleaned = value.strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    fail(f"Invalid date for {field_name}: '{value}'. Expected YYYY-MM-DD.")


def ahmr_expiration_date(signed: date) -> date:
    """Scouting America AHMR is valid through the end of the 12th calendar month."""
    exp_year = signed.year + 1
    exp_month = signed.month
    last_day = calendar.monthrange(exp_year, exp_month)[1]
    return date(exp_year, exp_month, last_day)


def cmd_safe_audit(args):
    youth = max(0, args.youth_count)
    adults = max(0, args.adult_count)
    female_youth = max(0, args.female_youth)
    female_adults = max(0, args.female_adults)

    if female_youth > youth:
        fail("--female-youth cannot exceed --youth-count.")
    if female_adults > adults:
        fail("--female-adults cannot exceed --adult-count.")

    checks = []

    def add_check(category: str, name: str, status: str, detail: str):
        checks.append({"category": category, "check": name, "status": status, "detail": detail})

    # 1. Two-Deep Leadership
    if adults >= 2:
        add_check(
            "Supervision (YPT)",
            "Two-Deep Leadership",
            "PASS",
            f"{adults} adults assigned (minimum 2 registered adults age 21+ with current YPT required).",
        )
    else:
        add_check(
            "Supervision (YPT)",
            "Two-Deep Leadership",
            "FAIL",
            f"Only {adults} adult(s) assigned. Scouting America strictly requires at least 2 registered adult leaders (21+) for every activity.",
        )

    # 2. Female Youth / Female Adult Rule
    if female_youth > 0:
        if female_adults >= 2:
            add_check(
                "Supervision (YPT)",
                "Female Adult Leadership",
                "PASS",
                f"{female_adults} registered female adults (21+) cover {female_youth} female youth with full backup.",
            )
        elif female_adults == 1:
            status = "WARN" if args.overnight else "PASS"
            detail = (
                f"1 registered female adult (21+) meets minimum YPT rule for {female_youth} female youth, "
                "but 2 are strongly recommended for overnight trips in case of emergency."
                if args.overnight
                else f"1 registered female adult (21+) meets YPT requirement for {female_youth} female youth."
            )
            add_check("Supervision (YPT)", "Female Adult Leadership", status, detail)
        else:
            add_check(
                "Supervision (YPT)",
                "Female Adult Leadership",
                "FAIL",
                f"{female_youth} female youth attending with 0 registered female adults (21+). Trip CANNOT proceed without a registered female adult leader.",
            )
    else:
        add_check("Supervision (YPT)", "Female Adult Leadership", "PASS", "No female youth listed on roster.")

    # 3. Adult-to-Youth Supervision Ratio
    ratio = round(youth / adults, 1) if adults > 0 else float("inf")
    if args.aquatics and adults > 0 and youth > adults * 10:
        add_check(
            "Supervision",
            "Aquatics Adult-to-Youth Ratio",
            "FAIL",
            f"Ratio is {ratio}:1 ({youth} youth / {adults} adults). Safety Afloat requires at least 1 adult per 10 youth.",
        )
    elif youth > 0 and adults > 0 and ratio > 10.0:
        add_check(
            "Supervision",
            "General Supervision Ratio",
            "WARN",
            f"Ratio is {ratio}:1 ({youth} youth / {adults} adults). Consider adding another registered adult for large group management.",
        )
    else:
        add_check(
            "Supervision",
            "General Supervision Ratio",
            "PASS",
            f"Supervision ratio is {ratio}:1 ({youth} youth / {adults} adults).",
        )

    # 4. Overnight Tenting & Registration
    if args.overnight:
        add_check(
            "Assessment (YPT)",
            "Overnight Registration & Tenting",
            "WARN",
            "All overnight adults must be registered Scouting America leaders with current YPT. Enforce separate youth/adult and male/female tenting and <=2-year youth tentmate age gap.",
        )

    # 5. AHMR Parts A/B vs Part C
    needs_part_c = args.high_adventure or args.duration_hours > 72.0
    if needs_part_c:
        add_check(
            "Fitness & Skill (AHMR)",
            "AHMR Parts A, B & C Required",
            "WARN",
            "Part C (signed healthcare provider physical exam within 12 months) is REQUIRED because outing is High Adventure or exceeds 72 consecutive hours.",
        )
    else:
        add_check(
            "Fitness & Skill (AHMR)",
            "AHMR Parts A & B Required",
            "PASS",
            "Collect current Annual Health & Medical Record Parts A & B (signed within 12 months) for all youth and adult participants.",
        )

    # 6. Aquatics Triggers
    if args.aquatics:
        add_check(
            "Equipment & Environment",
            "Safe Swim Defense / Safety Afloat",
            "WARN",
            "Aquatics activity flagged: verify current Safe Swim Defense (8 points) and/or Safety Afloat (9 points) adult certifications, BSA Swim Tests, USCG-approved PFDs, and buddy tags.",
        )

    # 7. Wilderness First Aid / Remote EMS
    if args.hours_from_ems >= 1.0 or args.high_adventure:
        add_check(
            "Fitness & Skill (Medical)",
            "Wilderness First Aid (WFA) & Evacuation Plan",
            "WARN",
            f"Outing is {args.hours_from_ems:.1f} hr(s) from EMS or High Adventure: ensure Wilderness First Aid & CPR/AED certified leadership, backcountry med kit, and written evacuation/comms plan.",
        )
    else:
        add_check(
            "Fitness & Skill (Medical)",
            "First Aid & Hazardous Weather",
            "PASS",
            "Confirm troop first aid kit, emergency contact roster, and at least one adult with current Hazardous Weather Training.",
        )

    has_fail = any(c["status"] == "FAIL" for c in checks)
    has_warn = any(c["status"] == "WARN" for c in checks)
    overall = "FAIL" if has_fail else ("WARN" if has_warn else "PASS")

    result = {
        "activity": args.activity,
        "overall_status": overall,
        "summary": {
            "pass_count": sum(1 for c in checks if c["status"] == "PASS"),
            "warn_count": sum(1 for c in checks if c["status"] == "WARN"),
            "fail_count": sum(1 for c in checks if c["status"] == "FAIL"),
        },
        "parameters": {
            "youth_count": youth,
            "adult_count": adults,
            "female_youth": female_youth,
            "female_adults": female_adults,
            "overnight": args.overnight,
            "aquatics": args.aquatics,
            "high_adventure": args.high_adventure,
            "hours_from_ems": args.hours_from_ems,
            "duration_hours": args.duration_hours,
        },
        "safe_checklist": checks,
    }
    print(json.dumps(result, indent=2))


def compute_noaa_heat_index(t: float, rh: float) -> float:
    """Exact NOAA/NWS Heat Index calculation (Rothfusz regression + Steadman adjustments)."""
    if t < 80.0:
        simple = 0.5 * (t + 61.0 + ((t - 68.0) * 1.2) + (rh * 0.094))
        return round(simple, 1)

    hi = (
        -42.379
        + 2.04901523 * t
        + 10.14333127 * rh
        - 0.22475541 * t * rh
        - 0.00683783 * t * t
        - 0.05481717 * rh * rh
        + 0.00122874 * t * t * rh
        + 0.00085282 * t * rh * rh
        - 0.00000199 * t * t * rh * rh
    )
    if rh < 13.0 and 80.0 <= t <= 112.0:
        adj = ((13.0 - rh) / 4.0) * math.sqrt((17.0 - abs(t - 95.0)) / 17.0)
        hi -= adj
    elif rh > 85.0 and 80.0 <= t <= 87.0:
        adj = ((rh - 85.0) / 10.0) * ((87.0 - t) / 5.0)
        hi += adj
    return round(hi, 1)


def compute_nws_wind_chill(t: float, v: float) -> float | None:
    """Exact NWS Wind Chill formula (defined for T <= 50 F and V >= 3 mph)."""
    if t > 50.0 or v < 3.0:
        return None
    wc = 35.74 + 0.6215 * t - 35.75 * (v ** 0.16) + 0.4275 * t * (v ** 0.16)
    return round(wc, 1)


def cmd_weather_risk(args):
    t = args.temp_f
    rh = max(0.0, min(100.0, args.humidity_pct))
    wind = max(0.0, args.wind_mph)

    heat_index = compute_noaa_heat_index(t, rh) if t >= 75.0 else None
    wind_chill = compute_nws_wind_chill(t, wind)

    risk_tier = "LOW"
    hazard_type = "Normal Conditions"
    actions = [
        "Follow standard Ten Essentials packing and buddy hydration checks.",
        "Monitor local NWS forecast and enforce the 30-30 lightning rule if thunderstorms develop.",
    ]

    if heat_index is not None and heat_index >= 80.0:
        hazard_type = "Heat Stress"
        if heat_index >= 125.0:
            risk_tier = "EXTREME DANGER"
            actions = [
                "CANCEL or suspend all outdoor physical activities immediately; heat stroke is highly likely.",
                "Move all scouts to air-conditioned shelter and monitor for heat illness.",
            ]
        elif heat_index >= 103.0:
            risk_tier = "DANGER"
            actions = [
                "Suspend strenuous hiking, sports, and pack loads; relocate to shaded/cooled areas.",
                "Mandate hydration every 15-20 minutes with electrolytes and active buddy heat checks.",
            ]
        elif heat_index >= 90.0:
            risk_tier = "EXTREME CAUTION"
            actions = [
                "Reduce exertion pace, schedule hikes for early morning, and take 10-minute shade breaks every 30-45 minutes.",
                "Target 16-32 oz water/hour per scout; watch for cramps, dizziness, or heavy sweating.",
            ]
        else:
            risk_tier = "CAUTION"
            actions = [
                "Enforce frequent water breaks, light breathable clothing, sun hats, and sunscreen.",
                "Monitor younger scouts closely during sustained uphill hikes.",
            ]
    elif wind_chill is not None or t <= 40.0:
        effective_cold = wind_chill if wind_chill is not None else t
        hazard_type = "Cold / Hypothermia & Frostbite"
        if effective_cold <= -20.0:
            risk_tier = "EXTREME DANGER"
            actions = [
                "Frostbite possible in <=15-30 minutes on exposed skin. Cancel routine tent campouts; require heated indoor shelter.",
                "If emergency exposure occurs, cover all skin with goggles/balaclava and limit exposure to minutes.",
            ]
        elif effective_cold <= 0.0:
            risk_tier = "DANGER"
            actions = [
                "Require full winter cold-weather camping gear (0°F or lower bags, dual pads, insulated boots, zero cotton).",
                "Enforce buddy frostbite checks (nose, cheeks, fingers, toes) every 20 minutes and hot calorie intake.",
            ]
        elif effective_cold <= 32.0:
            risk_tier = "EXTREME CAUTION"
            actions = [
                "Require insulated sleeping pads (R-value 4+), warm wool/synthetic base layers, beanies, and dry sleep clothes.",
                "Keep scouts dry; change damp socks/layers immediately and provide warm drinks.",
            ]
        else:
            risk_tier = "CAUTION"
            actions = [
                "Prime hypothermia zone if wet/windy (33°F–40°F): strictly enforce NO COTTON and quality rain shells.",
                "Watch for the 'umbles' (stumbles, mumbles, fumbles, grumbles) as early hypothermia warning signs.",
            ]

    result = {
        "inputs": {"temp_f": t, "humidity_pct": rh, "wind_mph": wind},
        "computed": {
            "noaa_heat_index_f": heat_index,
            "nws_wind_chill_f": wind_chill,
        },
        "assessment": {
            "hazard_type": hazard_type,
            "risk_tier": risk_tier,
            "recommended_actions": actions,
        },
    }
    print(json.dumps(result, indent=2))


def evaluate_ahmr(name: str, signed_str: str, trip: date, has_part_c: bool | None, require_part_c: bool) -> dict:
    signed = parse_iso_date(signed_str, f"signed_date ({name})")
    exp_date = ahmr_expiration_date(signed)
    days_left = (exp_date - trip).days

    issues = []
    if days_left < 0:
        status = "EXPIRED"
        issues.append(f"AHMR expired on {exp_date.isoformat()} ({abs(days_left)} days before trip).")
    elif days_left <= 30:
        status = "EXPIRING_SOON"
        issues.append(f"AHMR expires on {exp_date.isoformat()} ({days_left} days after trip start).")
    else:
        status = "VALID"

    if require_part_c and has_part_c is False:
        status = "MISSING_PART_C"
        issues.append("Trip requires AHMR Part C physician physical, which is marked missing.")

    return {
        "participant": name,
        "signed_date": signed.isoformat(),
        "valid_through": exp_date.isoformat(),
        "days_valid_past_trip": days_left,
        "has_part_c": has_part_c,
        "status": status,
        "issues": issues,
    }


def cmd_ahmr_check(args):
    trip_date = parse_iso_date(args.trip_date, "--trip-date") if args.trip_date else date.today()
    evaluations = []

    if args.signed_date:
        evaluations.append(
            evaluate_ahmr("Participant", args.signed_date, trip_date, None, args.require_part_c)
        )

    if args.records:
        p = Path(args.records).expanduser()
        if not p.exists():
            fail(f"AHMR records file not found: {p}")
        try:
            if p.suffix.lower() == ".json":
                raw = json.loads(p.read_text(encoding="utf-8-sig"))
                rows = raw.get("records", raw.get("participants", [])) if isinstance(raw, dict) else raw
                for idx, r in enumerate(rows, start=1):
                    name = str(r.get("name") or r.get("participant") or f"Participant {idx}")
                    sdate = str(r.get("signed_date") or r.get("date") or r.get("ahmr_date") or "")
                    part_c = r.get("has_part_c") if "has_part_c" in r else None
                    if sdate:
                        evaluations.append(evaluate_ahmr(name, sdate, trip_date, part_c, args.require_part_c))
            else:
                with p.open("r", encoding="utf-8-sig", newline="") as fh:
                    reader = csv.DictReader(fh)
                    for idx, row in enumerate(reader, start=1):
                        lmap = {k.strip().lower(): (v.strip() if isinstance(v, str) else "") for k, v in row.items() if k}
                        name = lmap.get("name") or lmap.get("participant") or lmap.get("scout") or f"Participant {idx}"
                        sdate = lmap.get("signed_date") or lmap.get("ahmr_date") or lmap.get("date") or lmap.get("exam_date") or ""
                        pc_raw = lmap.get("part_c") or lmap.get("has_part_c") or ""
                        part_c = None
                        if pc_raw:
                            part_c = pc_raw.lower() in ("true", "yes", "1", "y")
                        if sdate:
                            evaluations.append(evaluate_ahmr(name, sdate, trip_date, part_c, args.require_part_c))
        except Exception as exc:
            fail(f"Failed to parse AHMR records file '{p}': {exc}")

    if not evaluations:
        fail("Provide either --signed-date YYYY-MM-DD or --records <csv-or-json>.")

    result = {
        "trip_date": trip_date.isoformat(),
        "require_part_c": args.require_part_c,
        "total_checked": len(evaluations),
        "valid_count": sum(1 for e in evaluations if e["status"] in ("VALID", "EXPIRING_SOON")),
        "action_required_count": sum(1 for e in evaluations if e["status"] in ("EXPIRED", "MISSING_PART_C")),
        "results": evaluations,
    }
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="Scouting America Guide to Safe Scouting, Weather Risk & AHMR CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_safe = sub.add_parser("safe-audit", help="Run deterministic YPT & SAFE Checklist pre-trip audit")
    p_safe.add_argument("--activity", required=True, help="Activity or campout name")
    p_safe.add_argument("--youth-count", type=int, required=True, help="Total youth participants")
    p_safe.add_argument("--adult-count", type=int, required=True, help="Total registered adult leaders (21+)")
    p_safe.add_argument("--female-youth", type=int, default=0, help="Number of female youth participants")
    p_safe.add_argument("--female-adults", type=int, default=0, help="Number of registered female adult leaders (21+)")
    p_safe.add_argument("--overnight", action="store_true", help="Flag if activity includes overnight camping")
    p_safe.add_argument("--aquatics", action="store_true", help="Flag if activity includes swimming or boating")
    p_safe.add_argument("--high-adventure", action="store_true", help="Flag if activity is backcountry/high-adventure")
    p_safe.add_argument("--hours-from-ems", type=float, default=0.5, help="Estimated hours from definitive EMS care")
    p_safe.add_argument("--duration-hours", type=float, default=48.0, help="Total outing duration in consecutive hours")
    p_safe.set_defaults(func=cmd_safe_audit)

    p_wx = sub.add_parser("weather-risk", help="Compute NOAA Heat Index & NWS Wind Chill risk tier")
    p_wx.add_argument("--temp-f", type=float, required=True, help="Air temperature in Fahrenheit")
    p_wx.add_argument("--humidity-pct", type=float, default=50.0, help="Relative humidity percent (0-100)")
    p_wx.add_argument("--wind-mph", type=float, default=5.0, help="Wind speed in mph")
    p_wx.set_defaults(func=cmd_weather_risk)

    p_ahmr = sub.add_parser("ahmr-check", help="Check 12-month AHMR medical record expiration status")
    p_ahmr.add_argument("--records", default="", help="Path to CSV or JSON file of participant AHMR dates")
    p_ahmr.add_argument("--signed-date", default="", help="Single AHMR signed date (YYYY-MM-DD)")
    p_ahmr.add_argument("--trip-date", default="", help="Trip start date (YYYY-MM-DD; defaults to today)")
    p_ahmr.add_argument("--require-part-c", action="store_true", help="Require Part C physician exam (>72h / high adventure)")
    p_ahmr.set_defaults(func=cmd_ahmr_check)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
