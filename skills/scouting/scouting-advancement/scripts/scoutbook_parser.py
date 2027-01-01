#!/usr/bin/env python3
"""
Scouting Advancement & Scoutbook Analytics CLI for Nadia.
Parses Scoutbook/Internet Advancement CSV and PDF exports, audits rank and
Eagle Palm eligibility, and computes time-gated requirement check-in schedules.
Uses Python 3.10+ standard library only (with optional pypdf support for PDFs).
"""

import argparse
import calendar
import csv
from datetime import date, datetime, timedelta
import json
import os
from pathlib import Path
import re
import sys

SKILL_DIR = Path(__file__).resolve().parent.parent
REFERENCES_PATH = SKILL_DIR / "references" / "rank_requirements.json"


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


def load_rank_reference() -> dict:
    if not REFERENCES_PATH.exists():
        fail(f"Missing rank requirements reference file: {REFERENCES_PATH}")
    try:
        return json.loads(REFERENCES_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"Failed to read rank requirements JSON: {exc}")


def parse_iso_date(value: str, field_name: str) -> date:
    cleaned = value.strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    fail(f"Invalid date for {field_name}: '{value}'. Expected YYYY-MM-DD (or MM/DD/YYYY).")


def add_months(start: date, months: int) -> date:
    total_months = (start.year * 12 + (start.month - 1)) + months
    year = total_months // 12
    month = (total_months % 12) + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def normalize_rank_key(raw: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", raw.strip().lower()).strip("-")
    aliases = {
        "none": "none",
        "unranked": "none",
        "no-rank": "none",
        "new": "none",
        "scout": "scout",
        "tenderfoot": "tenderfoot",
        "second": "second-class",
        "second-class": "second-class",
        "2nd-class": "second-class",
        "first": "first-class",
        "first-class": "first-class",
        "1st-class": "first-class",
        "star": "star",
        "star-scout": "star",
        "life": "life",
        "life-scout": "life",
        "eagle": "eagle",
        "eagle-scout": "eagle",
    }
    return aliases.get(cleaned, cleaned)


def calculate_palms(mb_total: int, base_badges: int = 21, per_palm: int = 5) -> dict:
    extra = max(0, mb_total - base_badges)
    palms_earned = extra // per_palm
    remainder = extra % per_palm
    next_palm_badges_needed = per_palm - remainder if remainder > 0 else per_palm
    labels = ["Bronze", "Gold", "Silver"]
    palm_breakdown = []
    for idx in range(palms_earned):
        palm_breakdown.append(
            {
                "palm_number": idx + 1,
                "type": f"{labels[idx % 3]} Palm",
                "threshold_badges": base_badges + (idx + 1) * per_palm,
            }
        )
    return {
        "extra_badges_beyond_21": extra,
        "palms_qualified": palms_earned,
        "badges_needed_for_next_palm": next_palm_badges_needed,
        "next_palm_type": f"{labels[palms_earned % 3]} Palm",
        "palm_breakdown": palm_breakdown,
    }


def _pick_col(row: dict, candidates: list[str]) -> str:
    lower_map = {k.strip().lower(): (v.strip() if isinstance(v, str) else "") for k, v in row.items() if k}
    for cand in candidates:
        if cand in lower_map and lower_map[cand]:
            return lower_map[cand]
    for key, val in lower_map.items():
        if not val:
            continue
        for cand in candidates:
            if cand in key:
                return val
    return ""


def _parse_float(val: str) -> float | None:
    if not val:
        return None
    m = re.search(r"-?\d+(?:\.\d+)?", val.replace(",", ""))
    return float(m.group(0)) if m else None


def cmd_parse_csv(args):
    file_path = Path(args.file).expanduser()
    if not file_path.exists():
        fail(f"CSV file not found: {file_path}")

    try:
        with file_path.open("r", encoding="utf-8-sig", newline="") as fh:
            sample = fh.read(4096)
            fh.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
            reader = csv.DictReader(fh, dialect=dialect)
            headers = [h.strip() for h in (reader.fieldnames or []) if h]
            rows = list(reader)
    except Exception as exc:
        fail(f"Unable to parse CSV file '{file_path}': {exc}")

    scouts: dict[str, dict] = {}
    for idx, row in enumerate(rows, start=1):
        first = _pick_col(row, ["first name", "firstname", "scout first", "given name"])
        last = _pick_col(row, ["last name", "lastname", "scout last", "surname", "family name"])
        full = _pick_col(row, ["scout name", "full name", "name", "member name", "youth name"])
        if not full:
            full = " ".join(part for part in (first, last) if part).strip()
        bsa_id = _pick_col(row, ["bsa member id", "bsa id", "member id", "memberid", "bsaid"])
        key = bsa_id or full or f"row-{idx}"

        if key not in scouts:
            scouts[key] = {
                "name": full or f"Scout {idx}",
                "bsa_id": bsa_id or None,
                "patrol": _pick_col(row, ["patrol", "patrol name"]) or None,
                "current_rank": None,
                "rank_date": None,
                "positions": [],
                "merit_badges_earned": [],
                "merit_badges_partial": [],
                "activity_logs": {
                    "camping_nights": None,
                    "hiking_miles": None,
                    "service_hours": None,
                },
                "raw_record_count": 0,
            }

        entry = scouts[key]
        entry["raw_record_count"] += 1

        rank = _pick_col(row, ["current rank", "rank", "advancement", "advancement name"])
        adv_type = _pick_col(row, ["advancement type", "type", "record type"]).lower()
        date_earned = _pick_col(row, ["date earned", "rank date", "date completed", "completed", "awarded"])
        mb_name = _pick_col(row, ["merit badge", "badge", "badge name"])
        pct_str = _pick_col(row, ["percent", "% complete", "percent complete", "completion"])
        position = _pick_col(row, ["position", "leadership", "position of responsibility", "por"])

        if position and position not in entry["positions"]:
            entry["positions"].append(position)

        if "merit badge" in adv_type and rank and not mb_name:
            mb_name = rank
            rank = ""

        if rank and (not adv_type or "rank" in adv_type):
            entry["current_rank"] = rank
            if date_earned:
                entry["rank_date"] = date_earned

        if mb_name:
            pct = _parse_float(pct_str)
            is_partial = (pct is not None and pct < 100.0) or (
                not date_earned and "partial" in json.dumps(row).lower()
            )
            if is_partial:
                entry["merit_badges_partial"].append(
                    {"badge": mb_name, "percent_complete": pct}
                )
            else:
                if mb_name not in entry["merit_badges_earned"]:
                    entry["merit_badges_earned"].append(mb_name)

        nights = _parse_float(_pick_col(row, ["camping nights", "nights camped", "camping"]))
        miles = _parse_float(_pick_col(row, ["hiking miles", "miles hiked", "hiking"]))
        hours = _parse_float(_pick_col(row, ["service hours", "hours of service", "service"]))
        if nights is not None:
            entry["activity_logs"]["camping_nights"] = nights
        if miles is not None:
            entry["activity_logs"]["hiking_miles"] = miles
        if hours is not None:
            entry["activity_logs"]["service_hours"] = hours

    result = {
        "source_file": str(file_path),
        "format": "csv",
        "headers_detected": headers,
        "row_count": len(rows),
        "scout_count": len(scouts),
        "scouts": list(scouts.values()),
    }
    print(json.dumps(result, indent=2))


def cmd_parse_pdf(args):
    file_path = Path(args.file).expanduser()
    if not file_path.exists():
        fail(f"PDF file not found: {file_path}")

    try:
        import pypdf  # type: ignore
    except ImportError:
        fail(
            "Optional dependency 'pypdf' is not installed. Install it with 'pip install pypdf' "
            "to enable PDF text extraction, or export the report from Scoutbook as CSV and use 'parse-csv'.",
            optional_dependency="pypdf",
            source_file=str(file_path),
        )

    try:
        reader = pypdf.PdfReader(str(file_path))
        pages_text = [page.extract_text() or "" for page in reader.pages]
        full_text = "\n".join(pages_text)
    except Exception as exc:
        fail(f"Failed to read PDF '{file_path}': {exc}")

    bsa_ids = sorted(set(re.findall(r"(?:BSA\s*(?:Member\s*)?ID|Member\s*ID)\s*[:#]?\s*(\d{7,10})", full_text, re.I)))

    rank_patterns = ["Eagle", "Life", "Star", "First Class", "Second Class", "Tenderfoot", "Scout"]
    ranks_detected = []
    for rname in rank_patterns:
        pattern = re.compile(
            rf"\b{re.escape(rname)}\b[^\n]{{0,60}}?(?:(\d{{1,2}}/\d{{1,2}}/\d{{2,4}}|\d{{4}}-\d{{2}}-\d{{2}}))",
            re.I,
        )
        m = pattern.search(full_text)
        if m:
            ranks_detected.append({"rank": rname, "date_detected": m.group(1)})

    partial_matches = re.findall(
        r"([A-Z][A-Za-z0-9 &/'-]{2,45}?)\s*[-–(]?\s*(\d{1,2})\s*%\s*\)?",
        full_text,
    )
    partials = []
    seen_partials = set()
    for name, pct in partial_matches:
        clean_name = name.strip(" -:")
        if clean_name and clean_name.lower() not in seen_partials:
            seen_partials.add(clean_name.lower())
            partials.append({"name": clean_name, "percent_complete": int(pct)})

    camping_m = re.search(r"(?:Camping\s*Nights|Total\s*Nights\s*Camped|Nights\s*of\s*Camping)\s*[:#]?\s*(\d+(?:\.\d+)?)", full_text, re.I)
    hiking_m = re.search(r"(?:Hiking\s*Miles|Total\s*Miles\s*Hiked)\s*[:#]?\s*(\d+(?:\.\d+)?)", full_text, re.I)
    service_m = re.search(r"(?:Service\s*Hours|Total\s*Service\s*Hours)\s*[:#]?\s*(\d+(?:\.\d+)?)", full_text, re.I)

    mb_section = []
    for line in full_text.splitlines():
        m = re.search(r"([A-Z][A-Za-z &/'-]{2,40})\s+(?:MB|Merit Badge)\s*[:-]?\s*(\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2})?", line)
        if m:
            mb_section.append({"badge": m.group(1).strip(), "date": m.group(2)})

    result = {
        "source_file": str(file_path),
        "format": "pdf",
        "page_count": len(pages_text),
        "bsa_ids_detected": bsa_ids,
        "ranks_detected": ranks_detected,
        "merit_badges_detected": mb_section,
        "partials_detected": partials,
        "activity_logs": {
            "camping_nights": float(camping_m.group(1)) if camping_m else None,
            "hiking_miles": float(hiking_m.group(1)) if hiking_m else None,
            "service_hours": float(service_m.group(1)) if service_m else None,
        },
        "text_preview": full_text[:1500].strip(),
    }
    print(json.dumps(result, indent=2))


def cmd_audit(args):
    ref = load_rank_reference()
    ranks_by_id = {r["id"]: r for r in ref["ranks"]}
    current_key = normalize_rank_key(args.rank)

    as_of = parse_iso_date(args.as_of, "--as-of") if args.as_of else date.today()
    rank_date = parse_iso_date(args.rank_date, "--rank-date") if args.rank_date else None
    birth_date = parse_iso_date(args.birth_date, "--birth-date") if args.birth_date else None

    if current_key == "none":
        next_rank = ranks_by_id["scout"]
        current_rank_name = "Unranked"
    elif current_key in ranks_by_id:
        curr_obj = ranks_by_id[current_key]
        current_rank_name = curr_obj["name"]
        next_id = curr_obj.get("next_rank")
        next_rank = ranks_by_id.get(next_id)
    else:
        fail(
            f"Unknown rank '{args.rank}'. Supported values: none, Scout, Tenderfoot, Second Class, First Class, Star, Life, Eagle."
        )

    eagle_deadline_info = None
    if birth_date:
        eighteenth = add_months(birth_date, 18 * 12)
        last_eligible_day = eighteenth - timedelta(days=1)
        days_remaining = (last_eligible_day - as_of).days
        eagle_deadline_info = {
            "birth_date": birth_date.isoformat(),
            "eighteenth_birthday": eighteenth.isoformat(),
            "last_day_for_requirements": last_eligible_day.isoformat(),
            "days_remaining": days_remaining,
            "months_remaining_approx": round(days_remaining / 30.4375, 1),
            "aged_out": days_remaining < 0,
        }

    palm_info = calculate_palms(args.mb_total)

    if current_key == "eagle" or next_rank is None:
        result = {
            "as_of_date": as_of.isoformat(),
            "current_rank": "Eagle",
            "next_milestone": palm_info["next_palm_type"],
            "merit_badges_total": args.mb_total,
            "merit_badges_eagle": args.mb_eagle,
            "eagle_deadline": eagle_deadline_info,
            "eagle_palms": palm_info,
            "notes": [
                "Scout has already attained Eagle Scout rank.",
                ref["eagle_palms"]["post_eagle_rule"],
            ],
        }
        print(json.dumps(result, indent=2))
        return

    tenure_req = next_rank["tenure_months"]
    eligibility_date = add_months(rank_date, tenure_req) if (rank_date and tenure_req > 0) else (rank_date or as_of)
    days_until_tenure_met = max(0, (eligibility_date - as_of).days) if rank_date else None

    mb_total_gap = max(0, next_rank["merit_badges_total"] - args.mb_total)
    mb_eagle_gap = max(0, next_rank["merit_badges_eagle"] - args.mb_eagle)
    service_gap = max(0.0, round(next_rank["service_hours"] - args.service_hours, 2))
    conservation_req = next_rank.get("conservation_hours_min", 0)
    conservation_gap = max(0.0, round(conservation_req - args.conservation_hours, 2)) if conservation_req > 0 else 0.0
    por_req = next_rank["por_months"]
    por_gap = max(0.0, round(por_req - args.por_months, 2))

    # Minimum cumulative tenure from current rank to Eagle
    remaining_tenure_to_eagle = 0
    cursor = next_rank
    while cursor:
        remaining_tenure_to_eagle += cursor["tenure_months"]
        cursor = ranks_by_id.get(cursor.get("next_rank"))
    earliest_eagle_date = add_months(rank_date or as_of, remaining_tenure_to_eagle)

    alerts = []
    if eagle_deadline_info:
        if eagle_deadline_info["aged_out"]:
            alerts.append("CRITICAL: Scout has passed their 18th birthday Eagle Scout cutoff.")
        elif earliest_eagle_date > date.fromisoformat(eagle_deadline_info["last_day_for_requirements"]):
            alerts.append(
                f"CRITICAL: Minimum remaining tenure to Eagle ({remaining_tenure_to_eagle} months -> {earliest_eagle_date.isoformat()}) "
                f"exceeds 18th birthday cutoff ({eagle_deadline_info['last_day_for_requirements']})."
            )
        elif (date.fromisoformat(eagle_deadline_info["last_day_for_requirements"]) - earliest_eagle_date).days < 90:
            alerts.append("WARNING: Less than 90 days of schedule buffer between minimum Eagle tenure and 18th birthday.")

    if conservation_gap > 0:
        alerts.append(f"Life rank requires at least {conservation_req} conservation-related service hours ({conservation_gap} remaining).")
    if next_rank["id"] == "eagle":
        alerts.append("Eagle requires an approved Eagle Scout Service Project and an Eagle-eligible Position of Responsibility (Bugler does not count).")

    ready_now = (
        mb_total_gap == 0
        and mb_eagle_gap == 0
        and service_gap == 0
        and conservation_gap == 0
        and por_gap == 0
        and (days_until_tenure_met is None or days_until_tenure_met == 0)
    )

    result = {
        "as_of_date": as_of.isoformat(),
        "current_rank": current_rank_name,
        "current_rank_date": rank_date.isoformat() if rank_date else None,
        "next_rank": next_rank["name"],
        "next_rank_eligibility": {
            "tenure_required_months": tenure_req,
            "earliest_eligibility_date": eligibility_date.isoformat() if rank_date else None,
            "days_until_tenure_met": days_until_tenure_met,
            "requirements_met_on_paper": ready_now,
        },
        "gaps": {
            "merit_badges_total_required": next_rank["merit_badges_total"],
            "merit_badges_total_earned": args.mb_total,
            "merit_badges_total_missing": mb_total_gap,
            "merit_badges_eagle_required": next_rank["merit_badges_eagle"],
            "merit_badges_eagle_earned": args.mb_eagle,
            "merit_badges_eagle_missing": mb_eagle_gap,
            "service_hours_required": next_rank["service_hours"],
            "service_hours_logged": args.service_hours,
            "service_hours_missing": service_gap,
            "conservation_hours_required": conservation_req,
            "conservation_hours_logged": args.conservation_hours,
            "conservation_hours_missing": conservation_gap,
            "por_months_required": por_req,
            "por_months_completed": args.por_months,
            "por_months_missing": por_gap,
            "requires_eagle_project": next_rank["requires_eagle_project"],
        },
        "eagle_trajectory": {
            "minimum_tenure_months_to_eagle": remaining_tenure_to_eagle,
            "earliest_possible_eagle_date": earliest_eagle_date.isoformat(),
            "deadline": eagle_deadline_info,
        },
        "banked_eagle_palms_preview": palm_info,
        "alerts": alerts,
    }
    print(json.dumps(result, indent=2))


def cmd_clock_tracker(args):
    ref = load_rank_reference()
    clocks = ref.get("time_gated_clocks", {})
    clock = clocks.get(args.type)
    if not clock:
        fail(f"Unknown clock type '{args.type}'. Available: {', '.join(sorted(clocks.keys()))}")

    start = parse_iso_date(args.start_date, "--start-date")
    as_of = parse_iso_date(args.as_of, "--as-of") if args.as_of else date.today()

    milestones = []
    if clock["unit"] == "days":
        end_date = start + timedelta(days=clock["duration"])
        for d in clock.get("checkin_intervals_days", []):
            mdate = start + timedelta(days=d)
            milestones.append(
                {
                    "label": f"Day {d} Check-in" if d < clock["duration"] else f"Day {d} Completion",
                    "date": mdate.isoformat(),
                    "completed_as_of_today": as_of >= mdate,
                }
            )
    else:
        end_date = add_months(start, clock["duration"])
        for m in clock.get("checkin_intervals_months", []):
            mdate = add_months(start, m)
            milestones.append(
                {
                    "label": f"Month {m} Check-in" if m < clock["duration"] else f"Month {m} Completion",
                    "date": mdate.isoformat(),
                    "completed_as_of_today": as_of >= mdate,
                }
            )

    total_days = max(1, (end_date - start).days)
    elapsed_days = max(0, min(total_days, (as_of - start).days))
    remaining_days = max(0, (end_date - as_of).days)

    result = {
        "clock_type": args.type,
        "label": clock["label"],
        "start_date": start.isoformat(),
        "completion_date": end_date.isoformat(),
        "as_of_date": as_of.isoformat(),
        "total_duration_days": total_days,
        "elapsed_days": elapsed_days,
        "remaining_days": remaining_days,
        "percent_elapsed": round((elapsed_days / total_days) * 100.0, 1),
        "is_complete": as_of >= end_date,
        "milestones": milestones,
        "guidance": clock["guidance"],
    }
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="Scouting Advancement & Scoutbook Analytics CLI (Scouts BSA)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_csv = sub.add_parser("parse-csv", help="Parse a Scoutbook/Internet Advancement CSV export")
    p_csv.add_argument("--file", required=True, help="Path to CSV file")
    p_csv.set_defaults(func=cmd_parse_csv)

    p_pdf = sub.add_parser("parse-pdf", help="Parse a Scoutbook PDF report (uses optional pypdf)")
    p_pdf.add_argument("--file", required=True, help="Path to PDF file")
    p_pdf.set_defaults(func=cmd_parse_pdf)

    p_audit = sub.add_parser("audit", help="Audit rank eligibility, Eagle deadline, and Palm counts")
    p_audit.add_argument("--rank", required=True, help="Current rank (none, Scout, Tenderfoot, Second Class, First Class, Star, Life, Eagle)")
    p_audit.add_argument("--rank-date", default="", help="Date current rank was earned (YYYY-MM-DD)")
    p_audit.add_argument("--mb-total", type=int, default=0, help="Total merit badges earned")
    p_audit.add_argument("--mb-eagle", type=int, default=0, help="Eagle-required merit badges earned (max 14 slots)")
    p_audit.add_argument("--service-hours", type=float, default=0.0, help="Approved service hours toward next rank")
    p_audit.add_argument("--conservation-hours", type=float, default=0.0, help="Conservation service hours toward Life rank")
    p_audit.add_argument("--por-months", type=float, default=0.0, help="Months completed in eligible Position of Responsibility")
    p_audit.add_argument("--birth-date", default="", help="Scout birth date (YYYY-MM-DD) for 18th birthday Eagle cutoff")
    p_audit.add_argument("--as-of", default="", help="Evaluation date (YYYY-MM-DD; defaults to today)")
    p_audit.set_defaults(func=cmd_audit)

    p_clock = sub.add_parser("clock-tracker", help="Compute milestone check-in and completion dates for time-gated requirements")
    p_clock.add_argument("--start-date", required=True, help="Start date (YYYY-MM-DD)")
    p_clock.add_argument(
        "--type",
        required=True,
        choices=[
            "tenderfoot-fitness",
            "personal-fitness",
            "family-life-chores",
            "personal-management-budget",
            "star-tenure",
            "life-tenure",
            "eagle-tenure",
        ],
        help="Time-gated requirement clock type",
    )
    p_clock.add_argument("--as-of", default="", help="Evaluation date (YYYY-MM-DD; defaults to today)")
    p_clock.set_defaults(func=cmd_clock_tracker)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
