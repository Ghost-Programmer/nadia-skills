#!/usr/bin/env python3
"""
Troop Program, PLC Agenda, Court of Honor & Board of Review CLI for Nadia.
Generates 7-part troop meeting plans, monthly PLC agendas, Court of Honor
run-of-shows, and non-retesting Board of Review / Scoutmaster Conference prompts.
Uses Python 3.10+ standard library only.
"""

import argparse
from datetime import date, datetime
import json
import os
from pathlib import Path
import re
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


def cmd_meeting_plan(args):
    total = max(45, args.duration_min)
    meeting_date = args.date or date.today().isoformat()
    if args.date:
        try:
            datetime.strptime(args.date.strip(), "%Y-%m-%d")
        except ValueError:
            fail(f"Invalid --date '{args.date}'. Expected YYYY-MM-DD.")

    # Proportional 7-part allocation (canonical 90-min: 15, 5, 25, 15, 15, 10, 5)
    weights = [
        ("1. Preopening", 15 / 90, "Service Patrol / ASPL", f"Hands-on arrival activity warming up for '{args.theme}' and uniform/handbook check."),
        ("2. Opening Ceremony", 5 / 90, "Service Patrol / SPL", "Post colors, Pledge of Allegiance, Scout Oath, Scout Law, and Outdoor Code."),
        ("3. Skills Instruction", 25 / 90, "Troop Instructors / Guides", f"Tiered EDGE-method clinic on '{args.skill_topic}' (New Scout vs. Experienced tracks)."),
        ("4. Patrol Meetings", 15 / 90, "Patrol Leaders", "Patrol attendance, dues, upcoming campout menu/duty roster planning, and patrol cheer."),
        ("5. Interpatrol Activity", 15 / 90, "SPL / Program Patrol", f"High-energy interpatrol challenge: '{args.game}' reinforcing '{args.skill_topic}'."),
        ("6. Closing", 10 / 90, "SPL & Scoutmaster", "Troop announcements, Scoutmaster's Minute, and retiring the colors."),
        ("7. After the Meeting", 5 / 90, "SPL, ASPL, PLs & Scoutmaster", "5-minute PLC debrief (Roses/Thorns/Buds) and confirm next week's patrol assignments."),
    ]

    allocated = [max(3, round(total * w)) for _, w, _, _ in weights]
    diff = total - sum(allocated)
    allocated[2] = max(10, allocated[2] + diff)  # Absorb rounding in Skills Instruction

    schedule = []
    cursor = 0
    for (part_name, _, lead, activity), mins in zip(weights, allocated):
        schedule.append(
            {
                "part": part_name,
                "start_offset_min": cursor,
                "end_offset_min": cursor + mins,
                "duration_min": mins,
                "youth_lead": lead,
                "activity": activity,
            }
        )
        cursor += mins

    result = {
        "meeting_date": meeting_date,
        "monthly_theme": args.theme,
        "skill_topic": args.skill_topic,
        "interpatrol_game": args.game,
        "total_duration_min": total,
        "seven_part_schedule": schedule,
        "prep_checklist": [
            "Confirm flags, rope/training supplies, and game equipment with Quartermaster 48 hours prior.",
            "Verify Two-Deep Leadership (minimum 2 registered adults 21+) attending.",
            "Have Troop Scribe ready to log attendance and advancement sign-offs.",
        ],
    }
    print(json.dumps(result, indent=2))


def cmd_plc_agenda(args):
    agenda_items = [
        {
            "order": 1,
            "section": "Opening & Roll Call",
            "minutes": 5,
            "lead": "Senior Patrol Leader (SPL) & Scribe",
            "talking_points": [
                "Recite Scout Oath and Law.",
                "Record attendance (SPL, ASPL, Patrol Leaders, Troop Guides, Quartermaster, Scribe).",
            ],
        },
        {
            "order": 2,
            "section": "Review Last Month's Program",
            "minutes": 10,
            "lead": "SPL & Patrol Leaders",
            "talking_points": [
                "Conduct Roses, Thorns, and Buds review of recent troop meetings and campout.",
                "Capture actionable fixes for gear, cooking, or meeting pacing.",
            ],
        },
        {
            "order": 3,
            "section": f"Upcoming Outing Planning: {args.upcoming_campout}",
            "minutes": 15,
            "lead": "SPL, ASPL & Quartermaster",
            "talking_points": [
                f"Confirm departure/return times, packing list, and weather checks for '{args.upcoming_campout}'.",
                "Assign patrol menus, Grubmasters, duty rosters, and troop gear checkout.",
                "Confirm Two-Deep Leadership and AHMR compliance with Scoutmaster.",
            ],
        },
        {
            "order": 4,
            "section": f"Weekly Meeting Plans for {args.month} (Theme: {args.theme})",
            "minutes": 20,
            "lead": "SPL & Patrol Leaders",
            "talking_points": [
                f"Map 4 weekly skill instruction clinics supporting the '{args.theme}' theme.",
                "Assign Service Patrol, Program Patrol, Instructors, and Interpatrol Games for each meeting.",
            ],
        },
        {
            "order": 5,
            "section": "Advancement, Service & Ceremonies",
            "minutes": 10,
            "lead": "SPL & Troop Guides",
            "talking_points": [
                "Identify shared Tenderfoot–First Class requirements for group instruction.",
                "Coordinate upcoming conservation/community service projects, Boards of Review, and Court of Honor.",
            ],
        },
        {
            "order": 6,
            "section": "Scoutmaster's Coaching & Action Readback",
            "minutes": 5,
            "lead": "Scoutmaster & Scribe",
            "talking_points": [
                "Verify Troop Committee support needs (drivers, reservations, merit badge counselors).",
                "Scribe reads back action items and publishes minutes to patrol leaders.",
            ],
        },
    ]

    md_lines = [
        f"# Patrol Leaders' Council (PLC) Agenda — {args.month}",
        f"- **Program Theme**: {args.theme}",
        f"- **Upcoming Outing**: {args.upcoming_campout}",
        f"- **Estimated Duration**: {sum(i['minutes'] for i in agenda_items)} minutes",
        "",
    ]
    for item in agenda_items:
        md_lines.append(f"## {item['order']}. {item['section']} ({item['minutes']} min) — *{item['lead']}*")
        for tp in item["talking_points"]:
            md_lines.append(f"- {tp}")
        md_lines.append("")

    if args.format == "markdown":
        print("\n".join(md_lines))
        return

    print(
        json.dumps(
            {
                "month": args.month,
                "theme": args.theme,
                "upcoming_campout": args.upcoming_campout,
                "total_minutes": sum(i["minutes"] for i in agenda_items),
                "agenda": agenda_items,
                "markdown_preview": "\n".join(md_lines),
            },
            indent=2,
        )
    )


def parse_ranks_string(ranks_str: str) -> dict[str, int]:
    ranks: dict[str, int] = {}
    for entry in ranks_str.split(","):
        item = entry.strip()
        if not item:
            continue
        if ":" not in item:
            fail(f"Invalid --ranks entry '{item}'. Expected 'RankName:Count' (e.g., 'Tenderfoot:2,First Class:1').")
        rname, count_s = item.split(":", 1)
        try:
            cnt = int(count_s.strip())
        except ValueError:
            fail(f"Invalid integer count in --ranks entry '{item}'.")
        if cnt > 0:
            ranks[rname.strip()] = ranks.get(rname.strip(), 0) + cnt
    return ranks


def cmd_coh_script(args):
    rank_counts: dict[str, int] = {}
    merit_badge_count = max(0, args.merit_badges)
    special_awards: list[str] = []
    named_awards: dict = {}

    if args.awards:
        p = Path(args.awards).expanduser()
        if not p.exists():
            fail(f"Awards JSON file not found: {p}")
        try:
            raw = json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            fail(f"Failed to parse awards JSON '{p}': {exc}")

        if isinstance(raw.get("ranks"), dict):
            for k, v in raw["ranks"].items():
                if isinstance(v, list):
                    rank_counts[k] = len(v)
                    named_awards[k] = v
                else:
                    rank_counts[k] = int(v)
        if "merit_badges" in raw:
            if isinstance(raw["merit_badges"], list):
                merit_badge_count = len(raw["merit_badges"])
            else:
                merit_badge_count = int(raw["merit_badges"])
        if isinstance(raw.get("special_awards"), list):
            special_awards = [str(a) for a in raw["special_awards"]]

    if args.ranks:
        for k, v in parse_ranks_string(args.ranks).items():
            rank_counts[k] = rank_counts.get(k, 0) + v

    rank_order = ["Scout", "Tenderfoot", "Second Class", "First Class", "Star", "Life", "Eagle", "Eagle Palm"]
    ordered_ranks = []
    for r in rank_order:
        for k, v in rank_counts.items():
            if k.lower() == r.lower():
                ordered_ranks.append({"rank": k, "count": v, "recipients": named_awards.get(k, [])})
    for k, v in rank_counts.items():
        if not any(o["rank"].lower() == k.lower() for o in ordered_ranks):
            ordered_ranks.append({"rank": k, "count": v, "recipients": named_awards.get(k, [])})

    total_ranks = sum(r["count"] for r in ordered_ranks)
    mb_mins = max(5, min(20, round(merit_badge_count * 0.6))) if merit_badge_count > 0 else 0
    rank_mins = max(5, min(25, total_ranks * 2)) if total_ranks > 0 else 0

    run_of_show = [
        {"segment": "1. Opening & Flag Ceremony", "minutes": 5, "lead": "Youth MC (SPL) & Color Guard", "script_cue": f"Welcome families and guests to the {args.season} Court of Honor. Color Guard posts colors; lead Pledge, Scout Oath, and Scout Law."},
        {"segment": "2. Troop Adventures & Activity Recap", "minutes": 8, "lead": "SPL / Troop Historian", "script_cue": "Highlight recent campouts, hikes, conservation service hours, and upcoming troop adventures."},
        {"segment": "3. Special Recognitions & Youth Leadership", "minutes": 5, "lead": "SPL & Advancement Chair", "script_cue": f"Recognize special awards ({', '.join(special_awards) if special_awards else 'Totin Chip, Firemn Chit, leadership tenure'}) and thank Merit Badge Counselors."},
        {"segment": "4. Merit Badge Presentations", "minutes": mb_mins or 5, "lead": "Youth MC & Advancement Chair", "script_cue": f"Present {merit_badge_count} merit badge(s) earned since the last Court of Honor; highlight Eagle-required milestones."},
        {"segment": "5. Rank Advancement Ceremony", "minutes": rank_mins or 5, "lead": "SPL, Scoutmaster & Parents", "script_cue": f"Present {total_ranks} rank advancement(s) in order from Scout through Life/Eagle Palms; invite parents/guardians forward to pin rank patches."},
        {"segment": "6. Scoutmaster's Minute & Retiring the Colors", "minutes": 5, "lead": "Scoutmaster & Color Guard", "script_cue": "Deliver brief inspiring Scoutmaster's Minute, retire the colors, and dismiss to fellowship/refreshments."},
    ]

    result = {
        "season": args.season,
        "award_summary": {
            "total_rank_advancements": total_ranks,
            "ranks_breakdown": ordered_ranks,
            "total_merit_badges": merit_badge_count,
            "special_awards": special_awards,
        },
        "estimated_ceremony_minutes": sum(s["minutes"] for s in run_of_show),
        "run_of_show": run_of_show,
        "logistics_checklist": [
            "Audit all badges, cards, parent pins, and certificates 72 hours before ceremony.",
            "Confirm youth MC (great opportunity for Communication Merit Badge Req 8).",
            "Arrange US & Troop flags, podium/microphone, candle/table setup, and refreshments.",
        ],
    }
    print(json.dumps(result, indent=2))


BOR_BANKS = {
    "scout": {
        "rank": "Scout",
        "requires_bor": False,
        "policy_note": "Scout rank requires a Scoutmaster Conference ONLY (no Board of Review per Guide to Advancement).",
        "scoutmaster_conference_prompts": [
            "What made you want to join Scouts BSA, and what adventure are you most excited to try first?",
            "Which point of the Scout Law means the most to you right now, and why?",
            "How has your new patrol welcomed you, and who can you ask when you need help with a skill?",
            "What personal goal would you like to reach in your first six months with the troop?",
        ],
        "board_of_review_prompts": [],
    },
    "tenderfoot": {
        "rank": "Tenderfoot",
        "requires_bor": True,
        "policy_note": "Encouraging 15-minute conversation welcoming the Scout to their first Board of Review. Never retest knots or first aid.",
        "scoutmaster_conference_prompts": [
            "What was your favorite memory from your first overnight campout with the troop?",
            "What did you learn about yourself while tracking your 28-day physical fitness plan?",
            "Which Tenderfoot skill was hardest at first, and how did you overcome it?",
        ],
        "board_of_review_prompts": [
            "How is your patrol working together at meetings and campouts?",
            "Tell us about the service hour you completed—how did it help someone else?",
            "What does 'Be Prepared' mean to you in everyday life at school or home?",
            "What are you looking forward to on your path to Second Class?",
        ],
    },
    "second-class": {
        "rank": "Second Class",
        "requires_bor": True,
        "policy_note": "Focus on growing outdoor independence, patrol teamwork, and living the Scout Oath and Law (no skill retesting).",
        "scoutmaster_conference_prompts": [
            "Tell me about your 5-mile hike—what worked well with your gear and pace?",
            "How have you put the Outdoor Code or Leave No Trace into practice on troop campouts?",
            "Which newer Scout have you been able to help or encourage recently?",
        ],
        "board_of_review_prompts": [
            "What was your favorite troop outing so far, and what made it memorable?",
            "How do you handle disagreements or tough tasks inside your patrol?",
            "Tell us about your 2 hours of service and what you took away from it.",
            "What part of First Class are you most excited to tackle next?",
        ],
    },
    "first-class": {
        "rank": "First Class",
        "requires_bor": True,
        "policy_note": "First Class marks mastery of core Scoutcraft and transition toward youth leadership. Never retest skills.",
        "scoutmaster_conference_prompts": [
            "Looking back from joining to First Class, which outdoor skill are you proudest of mastering?",
            "What did you learn while serving as patrol cook or navigating the 1-mile orienteering course?",
            "Which Position of Responsibility interests you for Star rank, and why?",
        ],
        "board_of_review_prompts": [
            "How has Scouting changed your confidence or habits outside of troop meetings?",
            "If you could design the ideal troop campout for next season, where would we go and why?",
            "How can senior scouts make meetings even more fun and welcoming for brand-new scouts?",
            "Which merit badges are you thinking about starting first?",
        ],
    },
    "star": {
        "rank": "Star",
        "requires_bor": True,
        "policy_note": "Star emphasizes youth leadership, service, and self-directed merit badge exploration (no retesting).",
        "scoutmaster_conference_prompts": [
            "What was the biggest lesson you learned in your Position of Responsibility over the last 4 months?",
            "Which of your first 6 merit badges surprised you the most or sparked a lasting interest?",
            "How are you pacing your time-gated Eagle badges like Personal Fitness, Family Life, or Personal Management?",
        ],
        "board_of_review_prompts": [
            "Tell us about a time you had to lead or motivate other scouts when things didn't go as planned.",
            "Which of your 6 service hours meant the most to you and why?",
            "How does the troop's youth leadership (PLC) work well, and what one improvement would you suggest?",
            "What are your goals for Life rank and conservation service?",
        ],
    },
    "life": {
        "rank": "Life",
        "requires_bor": True,
        "policy_note": "Life prepares the Scout for Eagle leadership, mentoring younger youth, and conceiving an Eagle Service Project.",
        "scoutmaster_conference_prompts": [
            "How did teaching a younger Scout using the EDGE method sharpen your own leadership style?",
            "Tell me about your conservation service project—why does conservation matter to our community?",
            "What organizations or community needs are you considering for your Eagle Scout Service Project?",
        ],
        "board_of_review_prompts": [
            "How has your definition of leadership evolved since you were a Tenderfoot or First Class Scout?",
            "Which point of the Scout Law has challenged you most as a teenager, and how do you apply it?",
            "What is one legacy or improvement you want to leave for younger scouts in this troop?",
            "What timeline and support will help you reach Eagle comfortably before your 18th birthday?",
        ],
    },
    "eagle": {
        "rank": "Eagle",
        "requires_bor": True,
        "policy_note": "Eagle Board of Review celebrates a Scout's full journey, character, citizenship, and Eagle Service Project leadership (never a retest).",
        "scoutmaster_conference_prompts": [
            "Walk me through the moment during your Eagle Service Project when you felt most tested as a leader.",
            "What did you learn from working with your beneficiary, volunteers, and adult mentors?",
            "As an Eagle Scout, how will you continue to live the Scout Oath and Law in college, career, and community life?",
        ],
        "board_of_review_prompts": [
            "What changed between your Eagle Project Proposal/Plan and execution, and how did you lead your team through those changes?",
            "Of all 21+ merit badges you earned, which one had the biggest impact on your future ambitions?",
            "Tell us about your Statement of Ambitions and Life Purpose—what drives your goals?",
            "If a brand-new 11-year-old Scout asked you whether the trail to Eagle is worth it, what would you tell them?",
            "How will you give back to Scouting or your community after earning the Eagle Scout rank?",
        ],
    },
}


def cmd_bor_questions(args):
    key = re.sub(r"[^a-z0-9]+", "-", args.rank.strip().lower()).strip("-")
    bank = BOR_BANKS.get(key)
    if not bank:
        fail(f"Unknown rank '{args.rank}'. Choose from: {', '.join(BOR_BANKS.keys())}.")

    result = {
        "rank": bank["rank"],
        "requires_board_of_review": bank["requires_bor"],
        "guide_to_advancement_reminder": bank["policy_note"],
        "non_retesting_rule": "A Board of Review is NOT an examination or retest of requirements; it evaluates character, Scout spirit, and program quality.",
        "scoutmaster_conference_prompts": bank["scoutmaster_conference_prompts"],
        "board_of_review_prompts": bank["board_of_review_prompts"],
    }
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="Scouts BSA Troop Meeting, PLC, Court of Honor & Board of Review CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_meet = sub.add_parser("meeting-plan", help="Generate a 7-part Scouts BSA troop meeting schedule")
    p_meet.add_argument("--theme", required=True, help="Monthly program theme")
    p_meet.add_argument("--skill-topic", required=True, help="Skills instruction topic")
    p_meet.add_argument("--game", required=True, help="Interpatrol activity or game")
    p_meet.add_argument("--duration-min", type=int, default=90, help="Total meeting duration in minutes (default 90)")
    p_meet.add_argument("--date", default="", help="Meeting date (YYYY-MM-DD; defaults to today)")
    p_meet.set_defaults(func=cmd_meeting_plan)

    p_plc = sub.add_parser("plc-agenda", help="Generate a Patrol Leaders' Council monthly agenda")
    p_plc.add_argument("--month", required=True, help="Target month (e.g., 'May 2026')")
    p_plc.add_argument("--upcoming-campout", required=True, help="Upcoming campout or trek name")
    p_plc.add_argument("--theme", required=True, help="Monthly program theme")
    p_plc.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format (default json)")
    p_plc.set_defaults(func=cmd_plc_agenda)

    p_coh = sub.add_parser("coh-script", help="Generate a Court of Honor program summary and run-of-show")
    p_coh.add_argument("--season", required=True, help="Ceremony season/title (e.g., 'Spring 2026')")
    p_coh.add_argument("--awards", default="", help="Optional path to JSON file with ranks, merit_badges, and special_awards")
    p_coh.add_argument("--ranks", default="", help="Inline rank counts: 'Tenderfoot:2,First Class:1'")
    p_coh.add_argument("--merit-badges", type=int, default=0, help="Total merit badges to present")
    p_coh.set_defaults(func=cmd_coh_script)

    p_bor = sub.add_parser("bor-questions", help="Return non-retesting Board of Review & Scoutmaster Conference prompts")
    p_bor.add_argument(
        "--rank",
        required=True,
        choices=["scout", "tenderfoot", "second-class", "first-class", "star", "life", "eagle"],
        help="Target Scouts BSA rank",
    )
    p_bor.set_defaults(func=cmd_bor_questions)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
