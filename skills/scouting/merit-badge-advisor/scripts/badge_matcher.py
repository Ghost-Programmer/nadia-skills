#!/usr/bin/env python3
"""
Merit Badge Advisor & Troop Cohort Planner CLI for Nadia.
Queries the Scouting America merit badge catalog, audits all 14 Eagle-required
slots plus electives and Eagle Palms, and clusters scouts into optimal clinic cohorts.
Uses Python 3.10+ standard library only.
"""

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import sys

SKILL_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = SKILL_DIR / "references" / "merit_badges_catalog.json"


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


def load_catalog() -> dict:
    if not CATALOG_PATH.exists():
        fail(f"Merit badge catalog not found: {CATALOG_PATH}")
    try:
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"Failed to load merit badge catalog: {exc}")


def normalize_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", name.strip().lower()).strip()


def resolve_badge(name: str, catalog: dict) -> dict | None:
    target = normalize_name(name)
    aliases = {
        "cit in community": "citizenship in the community",
        "citizenship in community": "citizenship in the community",
        "cit in nation": "citizenship in the nation",
        "citizenship in nation": "citizenship in the nation",
        "cit in world": "citizenship in the world",
        "citizenship in world": "citizenship in the world",
        "cit in society": "citizenship in society",
        "eprep": "emergency preparedness",
        "e prep": "emergency preparedness",
        "env sci": "environmental science",
        "env science": "environmental science",
        "personal mgmt": "personal management",
        "pers management": "personal management",
        "pers fitness": "personal fitness",
        "comm": "communication",
        "communications": "communication",
    }
    target = aliases.get(target, target)
    for b in catalog["badges"]:
        if normalize_name(b["name"]) == target:
            return b
    for b in catalog["badges"]:
        if target and target in normalize_name(b["name"]):
            return b
    return None


def compute_palms(total_badges: int) -> dict:
    extra = max(0, total_badges - 21)
    palms = extra // 5
    labels = ["Bronze", "Gold", "Silver"]
    earned_list = [f"{labels[i % 3]} Palm (#{i + 1})" for i in range(palms)]
    remainder = extra % 5
    return {
        "extra_badges_beyond_21": extra,
        "palms_earned": palms,
        "palm_awards": earned_list,
        "badges_to_next_palm": 5 - remainder if remainder > 0 else 5,
        "next_palm": f"{labels[palms % 3]} Palm",
    }


def cmd_list(args):
    catalog = load_catalog()
    badges = catalog["badges"]
    if args.eagle_only:
        badges = [b for b in badges if b["eagle_required"]]
    if args.category:
        cat_q = args.category.strip().lower()
        badges = [b for b in badges if cat_q in b["category"].lower()]
    if args.outdoor_only:
        badges = [b for b in badges if b["outdoor_friendly"]]
    if args.time_gated:
        badges = [b for b in badges if b["time_gated_days"] > 0]

    print(
        json.dumps(
            {
                "count": len(badges),
                "filters": {
                    "eagle_only": args.eagle_only,
                    "category": args.category or None,
                    "outdoor_only": args.outdoor_only,
                    "time_gated": args.time_gated,
                },
                "badges": badges,
            },
            indent=2,
        )
    )


def cmd_info(args):
    catalog = load_catalog()
    badge = resolve_badge(args.badge, catalog)
    if not badge:
        fail(f"Merit badge '{args.badge}' not found in bundled catalog.")

    slot_info = None
    if badge["eagle_group"]:
        for slot in catalog["eagle_slots"]:
            if slot["slot_id"] == badge["eagle_group"]:
                slot_info = slot
                break

    print(
        json.dumps(
            {
                "badge": badge,
                "eagle_slot": slot_info,
            },
            indent=2,
        )
    )


def audit_earned_list(earned_raw: list[str], catalog: dict) -> dict:
    resolved_names = []
    unrecognized = []
    seen = set()

    for raw in earned_raw:
        item = raw.strip()
        if not item:
            continue
        matched = resolve_badge(item, catalog)
        canonical = matched["name"] if matched else item
        norm = normalize_name(canonical)
        if norm in seen:
            continue
        seen.add(norm)
        resolved_names.append(canonical)
        if not matched:
            unrecognized.append(item)

    earned_norm = {normalize_name(n): n for n in resolved_names}

    satisfied_slots = []
    missing_slots = []
    eagle_badges_counting_for_slots = set()
    overflow_choice_electives = []

    for slot in catalog["eagle_slots"]:
        matches = [b for b in slot["badges"] if normalize_name(b) in earned_norm]
        if matches:
            primary = matches[0]
            eagle_badges_counting_for_slots.add(normalize_name(primary))
            extras = matches[1:]
            overflow_choice_electives.extend(extras)
            satisfied_slots.append(
                {
                    "slot_id": slot["slot_id"],
                    "label": slot["label"],
                    "type": slot["type"],
                    "fulfilled_by": primary,
                    "additional_counted_as_elective": extras,
                }
            )
        else:
            missing_slots.append(
                {
                    "slot_id": slot["slot_id"],
                    "label": slot["label"],
                    "type": slot["type"],
                    "options": slot["badges"],
                }
            )

    electives_earned = [
        name for name in resolved_names if normalize_name(name) not in eagle_badges_counting_for_slots
    ]

    total_earned = len(resolved_names)
    slots_done = len(satisfied_slots)
    slots_missing = len(missing_slots)
    electives_required = 21 - 14  # 7
    electives_needed = max(0, electives_required - len(electives_earned))
    total_badges_needed_for_eagle = slots_missing + electives_needed

    return {
        "total_earned": total_earned,
        "eagle_slots_satisfied": slots_done,
        "eagle_slots_total": 14,
        "eagle_slots_missing_count": slots_missing,
        "electives_earned_count": len(electives_earned),
        "electives_needed_for_21": electives_needed,
        "total_additional_badges_needed_for_eagle": total_badges_needed_for_eagle,
        "eagle_mb_requirement_complete": slots_missing == 0 and total_earned >= 21,
        "satisfied_slots": satisfied_slots,
        "missing_slots": missing_slots,
        "electives_earned": electives_earned,
        "choice_group_overflow_electives": overflow_choice_electives,
        "unrecognized_counted_as_elective": unrecognized,
        "eagle_palms": compute_palms(total_earned),
    }


def cmd_eagle_audit(args):
    catalog = load_catalog()
    earned_list = [x.strip() for x in args.earned.split(",") if x.strip()]
    result = audit_earned_list(earned_list, catalog)
    print(json.dumps(result, indent=2))


def cmd_troop_cohorts(args):
    catalog = load_catalog()
    input_path = Path(args.input).expanduser()
    if not input_path.exists():
        fail(f"Input JSON file not found: {input_path}")

    try:
        raw = json.loads(input_path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        fail(f"Failed to parse JSON input '{input_path}': {exc}")

    scouts = raw.get("scouts", []) if isinstance(raw, dict) else raw
    if not isinstance(scouts, list) or not scouts:
        fail("Input JSON must contain a non-empty list of scouts (top-level list or 'scouts' key).")

    cohort_members: dict[str, dict] = {}

    def add_need(badge_name: str, scout_name: str, reason: str, eagle_req: bool):
        if badge_name not in cohort_members:
            b_info = resolve_badge(badge_name, catalog)
            cohort_members[badge_name] = {
                "badge": badge_name,
                "eagle_required": eagle_req,
                "category": b_info["category"] if b_info else "Elective / Custom",
                "time_gated_days": b_info["time_gated_days"] if b_info else 0,
                "outdoor_friendly": b_info["outdoor_friendly"] if b_info else False,
                "scouts": [],
                "partials_count": 0,
            }
        entry = cohort_members[badge_name]
        if not any(s["scout"] == scout_name for s in entry["scouts"]):
            entry["scouts"].append({"scout": scout_name, "reason": reason})
            if reason == "partial":
                entry["partials_count"] += 1

    scout_summaries = []
    for idx, scout in enumerate(scouts, start=1):
        name = scout.get("name") or f"Scout {idx}"
        earned = scout.get("earned") or []
        partials = scout.get("partials") or []
        explicit_needed = scout.get("needed") or []

        audit = audit_earned_list(earned, catalog)
        scout_summaries.append(
            {
                "name": name,
                "total_earned": audit["total_earned"],
                "eagle_slots_satisfied": audit["eagle_slots_satisfied"],
                "eagle_slots_missing": [s["label"] for s in audit["missing_slots"]],
            }
        )

        # Partials get highest finish-up synergy
        for p in partials:
            b_obj = resolve_badge(p, catalog)
            canonical = b_obj["name"] if b_obj else p
            add_need(canonical, name, "partial", bool(b_obj and b_obj["eagle_required"]))

        # Missing Eagle slots
        for slot in audit["missing_slots"]:
            target_label = slot["options"][0] if slot["type"] == "single" else slot["label"]
            add_need(target_label, name, "missing_eagle_slot", True)

        # Explicit requested/needed electives
        for req in explicit_needed:
            b_obj = resolve_badge(req, catalog)
            canonical = b_obj["name"] if b_obj else req
            add_need(canonical, name, "requested", bool(b_obj and b_obj["eagle_required"]))

    cohorts = []
    for c in cohort_members.values():
        c["scout_count"] = len(c["scouts"])
        cohorts.append(c)

    # Sort by: cohort size (desc), eagle_required (desc), partials_count (desc), badge name (asc)
    cohorts.sort(
        key=lambda x: (-x["scout_count"], -int(x["eagle_required"]), -x["partials_count"], x["badge"])
    )

    multi_scout_cohorts = [c for c in cohorts if c["scout_count"] >= 2]
    solo_needs = [c for c in cohorts if c["scout_count"] == 1]

    print(
        json.dumps(
            {
                "scout_count": len(scouts),
                "recommended_group_cohorts": multi_scout_cohorts,
                "individual_needs": solo_needs,
                "scout_summaries": scout_summaries,
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(
        description="Scouting America Merit Badge Advisor & Troop Cohort Planner CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List and filter merit badges from the catalog")
    p_list.add_argument("--eagle-only", action="store_true", help="Show only Eagle-required merit badges")
    p_list.add_argument("--category", default="", help="Filter by category substring (e.g. Outdoor, STEM, Health)")
    p_list.add_argument("--outdoor-only", action="store_true", help="Show only outdoor-friendly badges")
    p_list.add_argument("--time-gated", action="store_true", help="Show only time-gated badges (e.g. 90-day chores, 13-week budget)")
    p_list.set_defaults(func=cmd_list)

    p_info = sub.add_parser("info", help="Show detailed metadata, prerequisites, and Eagle slot for a badge")
    p_info.add_argument("--badge", required=True, help="Merit badge name")
    p_info.set_defaults(func=cmd_info)

    p_audit = sub.add_parser("eagle-audit", help="Audit 14 Eagle-required slots, electives to 21, and Eagle Palms")
    p_audit.add_argument("--earned", required=True, help="Comma-separated list of earned merit badges")
    p_audit.set_defaults(func=cmd_eagle_audit)

    p_cohorts = sub.add_parser("troop-cohorts", help="Cluster scouts into optimal troop merit badge clinic cohorts")
    p_cohorts.add_argument("--input", required=True, help="Path to JSON file containing scout badge records")
    p_cohorts.set_defaults(func=cmd_troop_cohorts)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
