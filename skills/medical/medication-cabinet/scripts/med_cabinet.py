#!/usr/bin/env python3
"""
Personal Medication Cabinet, Refill Tracker, FDA Recall Monitor & Doctor Visit Exporter for Nadia.
Manages a local JSON medication cabinet (default ~/.nadia/session/brain/medication_cabinet.json),
checks active FDA enforcement recalls via openFDA, and exports printable Doctor Visit Medication Lists.
"""

import argparse
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

OPENFDA_ENFORCEMENT_URL = "https://api.fda.gov/drug/enforcement.json"
USER_AGENT = "Nadia-Agent-MedicationCabinet/1.0"
DEFAULT_CABINET_FILE = Path.home() / ".nadia" / "session" / "brain" / "medication_cabinet.json"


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


def resolve_cabinet_path(file_arg: str) -> Path:
    if file_arg:
        return Path(file_arg).expanduser().resolve()
    return DEFAULT_CABINET_FILE


def load_cabinet(path: Path) -> dict:
    if not path.exists():
        return {"schema_version": "1.0", "updated_at": "", "medications": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("medications"), list):
            raise ValueError("Invalid medication cabinet JSON format.")
        return data
    except Exception as exc:
        print(json.dumps({"error": f"Failed to read medication cabinet '{path}': {exc}"}))
        sys.exit(1)


def save_cabinet(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def validate_iso_date(value: str) -> str:
    if not value:
        return ""
    try:
        parsed = date.fromisoformat(value.strip())
        return parsed.isoformat()
    except ValueError:
        print(json.dumps({"error": f"Invalid --refill-date '{value}'. Expected YYYY-MM-DD format."}))
        sys.exit(1)


def cmd_add(args):
    path = resolve_cabinet_path(args.file)
    refill_date = validate_iso_date(args.refill_date)
    cabinet = load_cabinet(path)
    meds = cabinet["medications"]

    name_clean = args.name.strip()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    existing_idx = None
    for idx, item in enumerate(meds):
        if item.get("name", "").strip().lower() == name_clean.lower():
            existing_idx = idx
            break

    if existing_idx is not None:
        entry = meds[existing_idx]
        entry["name"] = name_clean
        if args.dose:
            entry["dose"] = args.dose.strip()
        if args.frequency:
            entry["frequency"] = args.frequency.strip()
        if args.prescriber:
            entry["prescriber"] = args.prescriber.strip()
        if args.rx_number:
            entry["rx_number"] = args.rx_number.strip()
        if refill_date:
            entry["refill_date"] = refill_date
        if args.notes:
            entry["notes"] = args.notes.strip()
        entry["updated_at"] = now_iso
        action = "updated"
    else:
        entry = {
            "name": name_clean,
            "dose": args.dose.strip(),
            "frequency": args.frequency.strip(),
            "prescriber": args.prescriber.strip(),
            "rx_number": args.rx_number.strip(),
            "refill_date": refill_date,
            "notes": args.notes.strip(),
            "added_at": now_iso,
            "updated_at": now_iso,
        }
        meds.append(entry)
        action = "added"

    save_cabinet(path, cabinet)
    print(
        json.dumps(
            {
                "action": action,
                "file": str(path),
                "medication": entry,
                "total_medications": len(meds),
            },
            indent=2,
        )
    )


def cmd_remove(args):
    path = resolve_cabinet_path(args.file)
    cabinet = load_cabinet(path)
    meds = cabinet["medications"]
    target = args.name.strip().lower()

    new_meds = [m for m in meds if m.get("name", "").strip().lower() != target]
    if len(new_meds) == len(meds):
        print(json.dumps({"error": f"Medication '{args.name}' not found in cabinet '{path}'."}))
        sys.exit(1)

    cabinet["medications"] = new_meds
    save_cabinet(path, cabinet)
    print(
        json.dumps(
            {
                "action": "removed",
                "removed_name": args.name.strip(),
                "file": str(path),
                "remaining_count": len(new_meds),
            },
            indent=2,
        )
    )


def cmd_list(args):
    path = resolve_cabinet_path(args.file)
    cabinet = load_cabinet(path)
    meds = sorted(cabinet["medications"], key=lambda m: m.get("name", "").lower())
    print(
        json.dumps(
            {
                "file": str(path),
                "updated_at": cabinet.get("updated_at", ""),
                "count": len(meds),
                "medications": meds,
            },
            indent=2,
        )
    )


def cmd_refills(args):
    path = resolve_cabinet_path(args.file)
    cabinet = load_cabinet(path)
    today = date.today()
    days_ahead = args.days_ahead

    overdue = []
    due_soon = []
    upcoming = []
    unscheduled = []

    for med in cabinet["medications"]:
        rdate_str = (med.get("refill_date") or "").strip()
        if not rdate_str:
            unscheduled.append({"name": med.get("name"), "dose": med.get("dose", ""), "rx_number": med.get("rx_number", "")})
            continue
        try:
            rdate = date.fromisoformat(rdate_str)
        except ValueError:
            unscheduled.append({"name": med.get("name"), "refill_date": rdate_str, "note": "Unparseable date"})
            continue

        delta = (rdate - today).days
        item = {
            "name": med.get("name"),
            "dose": med.get("dose", ""),
            "frequency": med.get("frequency", ""),
            "prescriber": med.get("prescriber", ""),
            "rx_number": med.get("rx_number", ""),
            "refill_date": rdate_str,
            "days_until_refill": delta,
        }
        if delta < 0:
            item["status"] = "OVERDUE"
            overdue.append(item)
        elif delta <= days_ahead:
            item["status"] = "DUE_SOON"
            due_soon.append(item)
        else:
            item["status"] = "UPCOMING"
            upcoming.append(item)

    overdue.sort(key=lambda x: x["days_until_refill"])
    due_soon.sort(key=lambda x: x["days_until_refill"])
    upcoming.sort(key=lambda x: x["days_until_refill"])

    print(
        json.dumps(
            {
                "file": str(path),
                "reference_date": today.isoformat(),
                "days_ahead": days_ahead,
                "overdue_count": len(overdue),
                "due_soon_count": len(due_soon),
                "alerts": overdue + due_soon,
                "upcoming": upcoming,
                "unscheduled": unscheduled,
            },
            indent=2,
        )
    )


def query_fda_recalls(drug_name: str, limit: int, api_key: str) -> list[dict]:
    safe = drug_name.replace('"', "").strip()
    search_expr = (
        f'status:"Ongoing" AND (product_description:"{safe}" '
        f'OR openfda.generic_name:"{safe}" OR openfda.brand_name:"{safe}")'
    )
    params = {"search": search_expr, "limit": str(limit)}
    if api_key:
        params["api_key"] = api_key
    url = f"{OPENFDA_ENFORCEMENT_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("results") or []
    except urllib.error.HTTPError as he:
        if he.code == 404:
            return []
        raise


def cmd_check_recalls(args):
    path = resolve_cabinet_path(args.file)
    cabinet = load_cabinet(path)
    meds = cabinet["medications"]
    api_key = load_nadia_property("nadia.prop.openfda.apiKey", "FDA_API_KEY")

    try:
        results = []
        total_recalls = 0
        for med in meds:
            mname = med.get("name", "").strip()
            if not mname:
                continue
            raw_recalls = query_fda_recalls(mname, limit=args.limit, api_key=api_key)
            formatted = []
            for rec in raw_recalls:
                formatted.append(
                    {
                        "recall_number": rec.get("recall_number", ""),
                        "classification": rec.get("classification", ""),
                        "status": rec.get("status", ""),
                        "recalling_firm": rec.get("recalling_firm", ""),
                        "recall_initiation_date": rec.get("recall_initiation_date", ""),
                        "product_description": (rec.get("product_description") or "")[:300],
                        "reason_for_recall": rec.get("reason_for_recall", ""),
                        "distribution_pattern": rec.get("distribution_pattern", ""),
                        "voluntary_mandated": rec.get("voluntary_mandated", ""),
                    }
                )
            total_recalls += len(formatted)
            results.append(
                {
                    "medication": mname,
                    "dose": med.get("dose", ""),
                    "active_recall_count": len(formatted),
                    "recalls": formatted,
                }
            )

        print(
            json.dumps(
                {
                    "file": str(path),
                    "source": "openFDA Drug Enforcement Reports (status: Ongoing)",
                    "medication_count": len(meds),
                    "total_active_recalls_found": total_recalls,
                    "results": results,
                    "safety_note": "If a recall matches your medication, verify the lot number and manufacturer on your prescription bottle with your pharmacist before stopping any medication.",
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"FDA recall check failed: {exc}"}))
        sys.exit(1)


def build_visit_markdown(meds: list[dict], patient_name: str, allergies: str) -> str:
    today_str = date.today().isoformat()
    lines = [
        "# Doctor Visit Medication List",
        "",
        f"- **Patient:** {patient_name}",
        f"- **Date Generated:** {today_str}",
        f"- **Known Drug Allergies:** {allergies}",
        f"- **Active Medications:** {len(meds)}",
        "",
        "## Current Medications",
        "",
        "| Medication | Dose | Frequency | Prescriber | Rx Number | Next Refill | Notes |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    if not meds:
        lines.append("| *(No medications recorded)* | — | — | — | — | — | — |")
    else:
        for m in sorted(meds, key=lambda x: x.get("name", "").lower()):
            def esc(val: str) -> str:
                return (val or "—").replace("|", "\\|").replace("\n", " ")

            lines.append(
                f"| **{esc(m.get('name', ''))}** | {esc(m.get('dose', ''))} | {esc(m.get('frequency', ''))} "
                f"| {esc(m.get('prescriber', ''))} | {esc(m.get('rx_number', ''))} "
                f"| {esc(m.get('refill_date', ''))} | {esc(m.get('notes', ''))} |"
            )

    lines.extend(
        [
            "",
            "## Appointment Discussion Checklist",
            "",
            "- [ ] Review all prescription, over-the-counter (OTC), vitamin, and herbal supplements.",
            "- [ ] Confirm any dose changes, side effects, or upcoming refills needed.",
            "- [ ] Verify allergies and check for potential interactions before starting any new medication.",
            "",
            "> *Informational personal record generated for appointment preparation. Always confirm dosing and clinical changes with your licensed physician or pharmacist.*",
            "",
        ]
    )
    return "\n".join(lines)


def cmd_export_visit(args):
    path = resolve_cabinet_path(args.file)
    cabinet = load_cabinet(path)
    meds = cabinet["medications"]
    patient_name = args.patient_name.strip() or "Patient"
    allergies = args.allergies.strip() or "None reported"

    md = build_visit_markdown(meds, patient_name, allergies)
    output_file = ""
    if args.output:
        out_path = Path(args.output).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        output_file = str(out_path)

    if args.format == "markdown":
        print(md)
        return

    print(
        json.dumps(
            {
                "file": str(path),
                "patient_name": patient_name,
                "allergies": allergies,
                "generated_at": date.today().isoformat(),
                "medication_count": len(meds),
                "output_file": output_file or None,
                "markdown": md,
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(
        description="Manage a local medication cabinet, track refills, check active FDA recalls, and export Doctor Visit Medication Lists."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add or update a medication in the local cabinet")
    p_add.add_argument("--name", required=True, help="Medication name (e.g. Lisinopril)")
    p_add.add_argument("--dose", default="", help="Strength/dose (e.g. '10 mg')")
    p_add.add_argument("--frequency", default="", help="Dosing schedule (e.g. 'Once daily in morning')")
    p_add.add_argument("--prescriber", default="", help="Prescribing clinician name")
    p_add.add_argument("--rx-number", default="", help="Pharmacy prescription number")
    p_add.add_argument("--refill-date", default="", help="Next refill date in YYYY-MM-DD format")
    p_add.add_argument("--notes", default="", help="Additional notes (e.g. 'Take with food')")
    p_add.add_argument("--file", default="", help="Optional custom cabinet JSON file path")
    p_add.set_defaults(func=cmd_add)

    p_rm = sub.add_parser("remove", help="Remove a medication from the local cabinet")
    p_rm.add_argument("--name", required=True, help="Medication name to remove")
    p_rm.add_argument("--file", default="", help="Optional custom cabinet JSON file path")
    p_rm.set_defaults(func=cmd_remove)

    p_ls = sub.add_parser("list", help="List all medications stored in the cabinet")
    p_ls.add_argument("--file", default="", help="Optional custom cabinet JSON file path")
    p_ls.set_defaults(func=cmd_list)

    p_ref = sub.add_parser("refills", help="Flag overdue and upcoming medication refills")
    p_ref.add_argument("--days-ahead", type=int, default=14, help="Lookahead window in days (default: 14)")
    p_ref.add_argument("--file", default="", help="Optional custom cabinet JSON file path")
    p_ref.set_defaults(func=cmd_refills)

    p_rec = sub.add_parser("check-recalls", help="Query openFDA for active Class I/II/III recalls matching cabinet meds")
    p_rec.add_argument("--limit", type=int, default=5, help="Max recall records per medication (default: 5)")
    p_rec.add_argument("--file", default="", help="Optional custom cabinet JSON file path")
    p_rec.set_defaults(func=cmd_check_recalls)

    p_exp = sub.add_parser("export-visit", help="Export a printable Markdown Doctor Visit Medication List")
    p_exp.add_argument("--patient-name", default="Patient", help="Patient name for the report header")
    p_exp.add_argument("--allergies", default="None reported", help="Known drug allergies")
    p_exp.add_argument("--file", default="", help="Optional custom cabinet JSON file path")
    p_exp.add_argument("--output", default="", help="Optional path to save the Markdown report")
    p_exp.add_argument("--format", choices=["json", "markdown"], default="json", help="Stdout format (default: json)")
    p_exp.set_defaults(func=cmd_export_visit)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
