#!/usr/bin/env python3
"""
Eagle Scout Service Project Budget, Timeline & Workbook CLI for Nadia.
Computes BOM estimates, volunteer man-hours, fundraising rules, backward-planned
timelines against the 18th birthday cutoff, and populates the 4-phase workbook.
Uses Python 3.10+ standard library only.
"""

import argparse
import calendar
import csv
from datetime import date, datetime, timedelta
import json
import os
from pathlib import Path
import sys

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_DIR / "assets" / "eagle_workbook_template.md"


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
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    fail(f"Invalid date for {field_name}: '{value}'. Expected YYYY-MM-DD.")


def add_months(start: date, months: int) -> date:
    total_months = (start.year * 12 + (start.month - 1)) + months
    year = total_months // 12
    month = (total_months % 12) + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def parse_items_string(items_str: str) -> list[dict]:
    parsed = []
    for raw_entry in items_str.split(","):
        entry = raw_entry.strip()
        if not entry:
            continue
        parts = [p.strip() for p in entry.split(":")]
        if len(parts) != 3:
            fail(
                f"Invalid item format '{entry}'. Expected 'Name:Qty:UnitCost' (e.g., 'Lumber:12:8.50')."
            )
        name, qty_s, cost_s = parts
        try:
            qty = float(qty_s)
            unit_cost = float(cost_s.lstrip("$"))
        except ValueError:
            fail(f"Numeric parse error in item '{entry}'. Quantity and unit cost must be numbers.")
        if qty < 0 or unit_cost < 0:
            fail(f"Negative quantity or unit cost not allowed in item '{entry}'.")
        parsed.append({"item": name, "qty": qty, "unit_cost": unit_cost})
    return parsed


def load_materials_file(path_str: str) -> list[dict]:
    p = Path(path_str).expanduser()
    if not p.exists():
        fail(f"Materials file not found: {p}")

    suffix = p.suffix.lower()
    items = []
    try:
        if suffix == ".json":
            raw = json.loads(p.read_text(encoding="utf-8-sig"))
            rows = raw.get("items", raw.get("materials", [])) if isinstance(raw, dict) else raw
            for r in rows:
                name = str(r.get("item") or r.get("name") or r.get("description") or "Material").strip()
                qty = float(r.get("qty", r.get("quantity", 1)))
                unit_cost = float(str(r.get("unit_cost", r.get("price", r.get("cost", 0)))).lstrip("$"))
                items.append({"item": name, "qty": qty, "unit_cost": unit_cost})
        else:
            with p.open("r", encoding="utf-8-sig", newline="") as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    lmap = {k.strip().lower(): (v.strip() if isinstance(v, str) else "") for k, v in row.items() if k}
                    name = lmap.get("item") or lmap.get("name") or lmap.get("material") or lmap.get("description") or "Material"
                    qty = float(lmap.get("qty") or lmap.get("quantity") or 1)
                    cost_raw = lmap.get("unit_cost") or lmap.get("unit price") or lmap.get("price") or lmap.get("cost") or "0"
                    unit_cost = float(cost_raw.lstrip("$").replace(",", ""))
                    items.append({"item": name, "qty": qty, "unit_cost": unit_cost})
    except Exception as exc:
        fail(f"Failed to parse materials file '{p}': {exc}")

    return items


def cmd_estimate(args):
    items = []
    if args.materials:
        items.extend(load_materials_file(args.materials))
    if args.items:
        items.extend(parse_items_string(args.items))
    if not items:
        fail("Provide either --materials <json-or-csv> or --items 'Name:Qty:UnitCost,...'.")

    bom = []
    subtotal = 0.0
    for it in items:
        ext = round(it["qty"] * it["unit_cost"], 2)
        subtotal += ext
        bom.append(
            {
                "item": it["item"],
                "quantity": it["qty"],
                "unit_cost": round(it["unit_cost"], 2),
                "extended_cost": ext,
            }
        )

    subtotal = round(subtotal, 2)
    contingency_pct = max(0.0, args.contingency_pct)
    contingency_amount = round(subtotal * (contingency_pct / 100.0), 2)
    total_cost = round(subtotal + contingency_amount, 2)

    workday_hours = round(args.volunteers * args.hours_per_volunteer, 2)
    planning_hours = round(args.planning_hours, 2)
    total_man_hours = round(workday_hours + planning_hours, 2)

    fundraising_guidance = [
        "No Council Fundraising Application is required if funded strictly by the candidate, parents/relatives, the Scout's unit/chartered organization, or the beneficiary.",
        "A Council Fundraising Application IS required before soliciting money or non-nominal donated materials from outside businesses, individuals, or crowdfunding platforms.",
        "All leftover funds or unused donated materials belong to the project beneficiary.",
    ]
    if total_cost >= 500.0:
        fundraising_guidance.append(
            f"Estimated budget (${total_cost:,.2f}) is substantial: obtain written quotes from 2 suppliers, request beneficiary material support first, and allow 2-4 weeks for council fundraising review if external solicitation is planned."
        )
    elif total_cost == 0.0:
        fundraising_guidance.append("Zero-cost project: confirm whether tools or consumables require minor contingency coverage.")

    result = {
        "bill_of_materials": bom,
        "item_count": len(bom),
        "cost_summary": {
            "subtotal_usd": subtotal,
            "contingency_pct": contingency_pct,
            "contingency_usd": contingency_amount,
            "total_estimated_cost_usd": total_cost,
        },
        "labor_estimate": {
            "volunteers": args.volunteers,
            "hours_per_volunteer": args.hours_per_volunteer,
            "workday_man_hours": workday_hours,
            "planning_and_leadership_hours": planning_hours,
            "total_project_man_hours": total_man_hours,
            "estimated_cost_per_man_hour_usd": round(total_cost / total_man_hours, 2) if total_man_hours > 0 else 0.0,
        },
        "fundraising_guidance": fundraising_guidance,
    }
    print(json.dumps(result, indent=2))


def cmd_timeline(args):
    target_date = parse_iso_date(args.target_date, "--target-date")
    birth_date = parse_iso_date(args.birth_date, "--birth-date") if args.birth_date else None
    today = parse_iso_date(args.as_of, "--as-of") if args.as_of else date.today()

    eighteenth_bday = add_months(birth_date, 18 * 12) if birth_date else None
    last_req_day = (eighteenth_bday - timedelta(days=1)) if eighteenth_bday else None

    # Backward-planned standard Eagle project offsets from target final completion (Scoutmaster Conference / Final Report)
    offsets = [
        ("1. Proposal Draft & Beneficiary Meeting", -98, "Meet beneficiary, capture Before photos, draft Proposal."),
        ("2. Unit Leader & Committee Proposal Approval", -84, "Present Proposal to Scoutmaster and Troop Committee."),
        ("3. District / Council Proposal Approval", -70, "Submit signed Proposal for District/Council review (no work before this date)."),
        ("4. Detailed Project Plan & BOM Finalized", -56, "Complete design drawings, cut list, SAFE Checklist, and tool roster."),
        ("5. Fundraising Application Approval (if needed)", -49, "Obtain council sign-off before soliciting external donors."),
        ("6. Fundraising Execution & Materials Procurement", -35, "Collect donations, purchase/stage materials, confirm permits/811 locates."),
        ("7. Primary Project Workday(s)", -21, "Execute project with volunteer crew, log hours, capture During & After photos."),
        ("8. Punch-List / Rain-Date Buffer", -14, "Finish minor touch-ups and inspect site with beneficiary."),
        ("9. Final Project Report & Beneficiary Sign-off", -7, "Reconcile receipts/hours, turn over surplus funds, collect final signatures."),
        ("10. Scoutmaster Conference & Eagle Application Submission", 0, "Complete Scoutmaster Conference and submit Eagle Application (must occur BEFORE 18th birthday)."),
        ("11. Council Verification & Eagle Board of Review Target", 21, "Council verifies dates/badges; Eagle Board of Review may occur after 18th birthday per Guide to Advancement."),
    ]

    milestones = []
    for name, delta_days, desc in offsets:
        m_date = target_date + timedelta(days=delta_days)
        milestones.append(
            {
                "milestone": name,
                "target_date": m_date.isoformat(),
                "days_from_today": (m_date - today).days,
                "status": "PAST_OR_IMMEDIATE" if m_date <= today else "UPCOMING",
                "guidance": desc,
            }
        )

    warnings = []
    if milestones[0]["days_from_today"] < 0:
        warnings.append(
            f"Compressed schedule: standard 14-week proposal start ({milestones[0]['target_date']}) is already in the past relative to {today.isoformat()}. Expedite approvals immediately."
        )
    if last_req_day:
        buffer_days = (last_req_day - target_date).days
        if buffer_days < 0:
            warnings.append(
                f"CRITICAL: Target completion date ({target_date.isoformat()}) is AFTER the last eligible day before 18th birthday ({last_req_day.isoformat()}). Move target date earlier!"
            )
        elif buffer_days < 30:
            warnings.append(
                f"TIGHT DEADLINE: Only {buffer_days} day(s) of buffer remain between target completion ({target_date.isoformat()}) and 18th birthday cutoff ({last_req_day.isoformat()})."
            )

    result = {
        "as_of_date": today.isoformat(),
        "target_completion_date": target_date.isoformat(),
        "birth_date": birth_date.isoformat() if birth_date else None,
        "eighteenth_birthday": eighteenth_bday.isoformat() if eighteenth_bday else None,
        "last_eligible_requirement_date": last_req_day.isoformat() if last_req_day else None,
        "days_buffer_before_18": (last_req_day - target_date).days if last_req_day else None,
        "milestones": milestones,
        "warnings": warnings,
    }
    print(json.dumps(result, indent=2))


def cmd_init_workbook(args):
    if not TEMPLATE_PATH.exists():
        fail(f"Bundled workbook template not found: {TEMPLATE_PATH}")

    out_path = Path(args.output).expanduser()
    try:
        template = TEMPLATE_PATH.read_text(encoding="utf-8")
        populated = (
            template.replace("{{SCOUT_NAME}}", args.scout_name.strip())
            .replace("{{PROJECT_TITLE}}", args.project_title.strip())
            .replace("{{BENEFICIARY}}", args.beneficiary.strip())
            .replace("{{CREATED_DATE}}", date.today().isoformat())
        )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(populated, encoding="utf-8")
    except Exception as exc:
        fail(f"Failed to write workbook to '{out_path}': {exc}")

    print(
        json.dumps(
            {
                "status": "created",
                "output_path": str(out_path.resolve()),
                "scout_name": args.scout_name.strip(),
                "project_title": args.project_title.strip(),
                "beneficiary": args.beneficiary.strip(),
                "bytes_written": len(populated.encode("utf-8")),
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(
        description="Eagle Scout Service Project Budget, Timeline & Workbook CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_est = sub.add_parser("estimate", help="Estimate BOM costs, contingency, man-hours, and fundraising rules")
    p_est.add_argument("--materials", default="", help="Path to JSON or CSV materials file")
    p_est.add_argument("--items", default="", help="Inline BOM string: 'Item:Qty:UnitCost,Item2:Qty:UnitCost'")
    p_est.add_argument("--contingency-pct", type=float, default=15.0, help="Contingency percentage (default 15)")
    p_est.add_argument("--volunteers", type=int, default=10, help="Estimated volunteer headcount")
    p_est.add_argument("--hours-per-volunteer", type=float, default=4.0, help="Average workday hours per volunteer")
    p_est.add_argument("--planning-hours", type=float, default=20.0, help="Candidate planning & leadership hours")
    p_est.set_defaults(func=cmd_estimate)

    p_time = sub.add_parser("timeline", help="Generate backward-planned Eagle project milestones")
    p_time.add_argument("--target-date", required=True, help="Target completion / Scoutmaster Conference date (YYYY-MM-DD)")
    p_time.add_argument("--birth-date", default="", help="Scout birth date (YYYY-MM-DD) for 18th birthday cutoff check")
    p_time.add_argument("--as-of", default="", help="Reference today date (YYYY-MM-DD; defaults to today)")
    p_time.set_defaults(func=cmd_timeline)

    p_init = sub.add_parser("init-workbook", help="Write a populated 4-phase Markdown Eagle workbook")
    p_init.add_argument("--scout-name", required=True, help="Eagle candidate full name")
    p_init.add_argument("--project-title", required=True, help="Project title")
    p_init.add_argument("--beneficiary", required=True, help="Beneficiary organization name")
    p_init.add_argument("--output", required=True, help="Output Markdown file path")
    p_init.set_defaults(func=cmd_init_workbook)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
