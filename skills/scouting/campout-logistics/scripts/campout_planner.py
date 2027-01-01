#!/usr/bin/env python3
"""
Campout Logistics & Recreation.gov RIDB CLI for Nadia.
Generates Scouting America packing lists, patrol menus & budgets, balanced
rotating duty rosters, and queries Recreation.gov RIDB API for campsites.
Uses Python 3.10+ standard library only.
"""

import argparse
import json
import math
import os
from pathlib import Path
import sys
import urllib.parse
import urllib.request

RIDB_FACILITIES_URL = "https://ridb.recreation.gov/api/v1/facilities"
USER_AGENT = "Nadia-Agent-CampoutLogistics/1.0"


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


def http_get_json(url: str, headers: dict = None) -> dict:
    req_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def cmd_packing_list(args):
    nights = max(1, args.nights)
    days = nights + 1

    ten_essentials = [
        "Pocketknife (with current Totin' Chip) / multitool",
        "Personal first aid kit",
        "Extra clothing (weather-appropriate layers)",
        "Rain gear (waterproof jacket/poncho)",
        "Water bottle(s) (minimum 2 liters total capacity)",
        "Headlamp or flashlight with extra batteries",
        "Trail food (high-energy snacks)",
        "Matches / fire starter in waterproof container (with Firem'n Chit)",
        "Sun protection (sunscreen, sunglasses, brimmed hat)",
        "Map and compass",
    ]

    personal_clothing = [
        f"Moisture-wicking t-shirts ({min(days, 4)})",
        f"Hiking pants / shorts ({min(days, 2)})",
        f"Wool or synthetic hiking socks ({days + 1} pairs)",
        f"Underwear ({days} pairs)",
        "Sturdy hiking boots / trail shoes",
        "Sleepwear (clean dry set dedicated for sleeping)",
        "Scout Field Uniform (Class A) for travel & flags",
        "Scout Activity Shirt (Class B)",
    ]

    sleep_and_personal = [
        "Mess kit (bowl, cup, spork) and mesh dunk bag",
        "Toiletries (toothbrush, toothpaste, biodegradable soap, camp towel)",
        "Whistle on lanyard",
        "Scouts BSA Handbook & pen in zip-top bag",
        "Personal trash / Ziploc pack-out bags",
    ]

    if args.season == "summer":
        sleep_and_personal.insert(0, "Sleeping bag rated 40°F–50°F + lightweight sleeping pad")
        personal_clothing.extend(["Swimsuit & quick-dry towel (if aquatics planned)", "Insect repellent / bug net"])
    elif args.season == "spring-fall":
        sleep_and_personal.insert(0, "Sleeping bag rated 20°F–30°F + insulated sleeping pad (R-value 3+)")
        personal_clothing.extend(
            [
                "Fleece or synthetic puffy insulating jacket",
                "Thermal base layer (top & bottom — NO cotton)",
                "Warm beanie / stocking cap and light gloves",
            ]
        )
    else:  # winter
        sleep_and_personal.insert(0, "Winter sleeping bag rated 0°F or lower + dual sleeping pads (combined R-value 5+)")
        personal_clothing.extend(
            [
                "Heavyweight thermal base layers (wool or synthetic — strictly NO cotton)",
                "Insulated waterproof winter jacket & snow/wind pants",
                "Waterproof insulated winter boots & gaiters",
                "Warm wool beanie, balaclava/neck gaiter, insulated gloves + spare dry mittens",
                "Dedicated dry wool sleeping socks + chemical hand/foot warmers",
            ]
        )

    if args.type == "car-camping":
        patrol_gear = [
            "Patrol tents with groundcloths, stakes, and guylines",
            "Patrol chuck box (spices, utensils, cutting boards, pot lifters)",
            "Two-burner propane camp stove + fuel cylinders + lighter",
            "Dutch oven & cast-iron skillet (if fire cooking)",
            "3-pot dishwashing station (biodegradable soap, bleach/sanitizer tablets, scrubbers, strainer)",
            "5-gallon water jugs (2) & insulated food coolers with ice",
            "Dining fly / tarp, poles, and 50 ft paracord",
            "Patrol lantern, troop first aid kit, trash bags, and fire bucket",
        ]
        pack_guidance = "Duffel bag or framed pack; keep total gear organized for easy trailer/trunk loading."
    elif args.type == "backpacking":
        patrol_gear = [
            "Lightweight backpacking tents (split tent body, fly, and poles among tentmates)",
            "Backpacking stoves (isobutane/canister) + fuel + windscreen",
            "Lightweight cook pots (1 per 3–4 scouts) + long-handle spoon",
            "Water filtration / gravity filter + backup purification tablets",
            "Bear canisters or bear-hang bags with 50 ft slick cord & carabiner",
            "Trowel and Leave No Trace hygiene kit (cathole supplies)",
            "Group wilderness first aid kit, repair kit (duct tape, cordage), and PLB/satellite communicator",
        ]
        pack_guidance = "Internal/external frame backpack (50–65L); keep loaded pack weight under 20%–25% of scout body weight."
    else:  # high-adventure
        patrol_gear = [
            "Crew ultralight shelters / tarps with high-wind stakes",
            "High-efficiency expedition stoves + fuel contingency (+20%)",
            "Redundant water treatment (gravity filter + chemical backup)",
            "Crew food bear-vaults / bear-hang kits & smellables dry bags",
            "Comprehensive Wilderness First Aid kit + SAM splint + emergency bivy",
            "Satellite messenger / PLB, topo maps in waterproof cases, and crew repair kit",
            "Activity-specific technical gear (dry bags, PFD, trekking poles, microspikes, etc.)",
        ]
        pack_guidance = "Shakedown mandatory 2 weeks prior; enforce strict ultralight pack weight targets and crew gear split."

    result = {
        "trip_profile": {
            "season": args.season,
            "trip_type": args.type,
            "nights": nights,
            "days": days,
            "pack_guidance": pack_guidance,
        },
        "ten_essentials": ten_essentials,
        "personal_clothing": personal_clothing,
        "sleep_and_personal_gear": sleep_and_personal,
        "patrol_and_troop_gear": patrol_gear,
        "safety_reminders": [
            "Cotton kills in cool/wet weather: wear synthetic or merino wool layers.",
            "No food, toothpaste, or smellables inside sleeping tents.",
            "Verify AHMR Parts A & B (plus Part C if >72 hours or high adventure).",
        ],
    }
    print(json.dumps(result, indent=2))


def cmd_menu_budget(args):
    scouts = max(1, args.scouts)
    adults = max(0, args.adults)
    total_people = scouts + adults
    nights = max(1, args.nights)
    budget_pp = max(1.0, args.budget_per_person)
    total_budget = round(total_people * budget_pp, 2)

    meals = []
    meals.append({"day": 1, "meal": "Evening Cracker Barrel", "menu": "Crackers, cheddar cheese, summer sausage/pepperoni, apples", "est_cost_pp": 2.25})
    for day_idx in range(2, nights + 1):
        meals.append({"day": day_idx, "meal": "Breakfast", "menu": "Scrambled eggs, breakfast burritos/pancakes, bacon/sausage, fruit, hot cocoa", "est_cost_pp": 4.00})
        meals.append({"day": day_idx, "meal": "Trail Lunch", "menu": "Tortilla wraps (turkey/ham or sunbutter), trail mix, baby carrots, granola bars", "est_cost_pp": 3.50})
        meals.append({"day": day_idx, "meal": "Dinner", "menu": "One-pot camp chili or foil-packet chicken & veggies, cornbread, Dutch oven cobbler", "est_cost_pp": 5.75})
        meals.append({"day": day_idx, "meal": "Evening Cracker Barrel", "menu": "Popcorn / s'mores / pretzels & hot cider", "est_cost_pp": 1.75})
    meals.append({"day": nights + 1, "meal": "Departure Breakfast", "menu": "Instant oatmeal packets, bagels with cream cheese, bananas, juice", "est_cost_pp": 2.75})

    estimated_menu_pp = round(sum(m["est_cost_pp"] for m in meals), 2)
    estimated_menu_total = round(estimated_menu_pp * total_people, 2)
    full_days = max(0, nights - 1)

    grocery_list = [
        {"item": "Eggs (dozen)", "quantity": math.ceil((total_people * 2 * max(1, full_days)) / 12), "unit": "dozen"},
        {"item": "Flour Tortillas (10-ct packs)", "quantity": math.ceil((total_people * 2 * max(1, full_days)) / 10), "unit": "packs"},
        {"item": "Deli Meat / Protein or Sunbutter", "quantity": round(total_people * 0.25 * max(1, full_days), 1), "unit": "lbs"},
        {"item": "Ground Beef / Chicken for Dinner", "quantity": round(total_people * 0.4 * max(1, full_days), 1), "unit": "lbs"},
        {"item": "Cheddar / Shredded Cheese", "quantity": math.ceil(total_people * 0.2 * nights), "unit": "lbs"},
        {"item": "Instant Oatmeal Variety Box (10-ct)", "quantity": math.ceil((total_people * 2) / 10), "unit": "boxes"},
        {"item": "Bagels (6-ct bags) & Cream Cheese", "quantity": math.ceil(total_people / 6), "unit": "bags"},
        {"item": "Fresh Fruit (apples/bananas/oranges)", "quantity": total_people * (nights + 1), "unit": "pieces"},
        {"item": "Trail Mix & Granola Bars", "quantity": total_people * max(1, nights), "unit": "servings"},
        {"item": "Crackers & Cracker Barrel Snacks", "quantity": math.ceil(total_people / 4) * nights, "unit": "boxes"},
        {"item": "Dinner Sides (beans/rice/pasta/veggies)", "quantity": math.ceil(total_people / 4) * max(1, full_days), "unit": "family packs"},
        {"item": "Hot Cocoa / Cider & Drink Mix", "quantity": math.ceil(total_people / 8), "unit": "canisters"},
        {"item": "Cooking Oil, Foil, Paper Towels, Trash Bags", "quantity": 1, "unit": "patrol kit"},
    ]

    budget_delta = round(total_budget - estimated_menu_total, 2)
    result = {
        "headcount": {"scouts": scouts, "adults": adults, "total_people": total_people},
        "nights": nights,
        "meal_count": len(meals),
        "budget": {
            "target_budget_per_person_usd": round(budget_pp, 2),
            "target_total_budget_usd": total_budget,
            "estimated_cost_per_person_usd": estimated_menu_pp,
            "estimated_total_cost_usd": estimated_menu_total,
            "variance_usd": budget_delta,
            "within_budget": budget_delta >= 0,
            "cost_per_meal_per_person_usd": round(estimated_menu_pp / len(meals), 2),
        },
        "meal_schedule": meals,
        "scaled_grocery_list": grocery_list,
        "planning_notes": [
            "Confirm all scout/adult food allergies (nut-free, gluten-free, dairy-free) before shopping.",
            "Shop as a patrol with Youth Grubmaster leading checkout and receipt tracking.",
        ],
    }
    print(json.dumps(result, indent=2))


def cmd_duty_roster(args):
    scouts = [s.strip() for s in args.scouts.split(",") if s.strip()]
    if not scouts:
        fail("Provide at least one scout name in --scouts (comma-separated).")

    meals_count = max(1, args.meals)
    roles = ["Head Cook", "Assistant Cook", "Fire/Stove", "Water/Cleanup", "Site/Sanitation"]
    meal_labels = [
        "Meal 1 (Fri Cracker Barrel / Dinner)",
        "Meal 2 (Sat Breakfast)",
        "Meal 3 (Sat Lunch)",
        "Meal 4 (Sat Dinner)",
        "Meal 5 (Sun Breakfast)",
        "Meal 6 (Sun Lunch)",
    ]

    roster = []
    assignment_counts = {s: 0 for s in scouts}
    role_history = {s: [] for s in scouts}
    n = len(scouts)

    for m_idx in range(meals_count):
        label = meal_labels[m_idx] if m_idx < len(meal_labels) else f"Meal {m_idx + 1}"
        shift = m_idx % n
        rotated = scouts[shift:] + scouts[:shift]
        assignments = {}
        for r_idx, role in enumerate(roles):
            assigned = rotated[r_idx % n]
            assignments[role] = assigned
            assignment_counts[assigned] += 1
            role_history[assigned].append(f"{label}: {role}")
        off_duty = [s for s in scouts if s not in assignments.values()]
        roster.append(
            {
                "meal_number": m_idx + 1,
                "meal": label,
                "duties": assignments,
                "rest_or_floater": off_duty,
            }
        )

    result = {
        "patrol_size": n,
        "meals_scheduled": meals_count,
        "roles": roles,
        "duty_roster": roster,
        "fairness_summary": [
            {"scout": s, "total_duties": assignment_counts[s], "assignments": role_history[s]}
            for s in scouts
        ],
    }
    print(json.dumps(result, indent=2))


def cmd_campsites(args):
    api_key = load_nadia_property("nadia.prop.recreationgov.apiKey", "RECREATION_GOV_API_KEY")
    if not api_key:
        fail(
            "Missing required property nadia.prop.recreationgov.apiKey in ~/.nadia/nadia.properties "
            "(or RECREATION_GOV_API_KEY env var). Register for a free API key at https://ridb.recreation.gov/.",
            property="nadia.prop.recreationgov.apiKey",
        )

    params: dict[str, str] = {"limit": str(max(1, min(args.limit, 50))), "activity": "CAMPING"}
    if args.state:
        params["state"] = args.state.strip().upper()
    if args.query:
        params["query"] = args.query.strip()
    if args.lat is not None and args.lon is not None:
        params["latitude"] = str(args.lat)
        params["longitude"] = str(args.lon)
        params["radius"] = str(args.radius_miles)

    url = f"{RIDB_FACILITIES_URL}?{urllib.parse.urlencode(params)}"
    try:
        data = http_get_json(url, {"apikey": api_key})
        facilities = []
        for f in data.get("RECDATA", []):
            fid = f.get("FacilityID")
            lat = f.get("FacilityLatitude")
            lon = f.get("FacilityLongitude")
            desc = (f.get("FacilityDescription") or "").strip()
            if len(desc) > 300:
                desc = desc[:297] + "..."
            facilities.append(
                {
                    "facility_id": fid,
                    "name": f.get("FacilityName"),
                    "type": f.get("FacilityTypeDescription"),
                    "latitude": lat,
                    "longitude": lon,
                    "reservable": f.get("Reservable"),
                    "phone": f.get("FacilityPhone"),
                    "email": f.get("FacilityEmail"),
                    "reservation_url": f"https://www.recreation.gov/camping/campgrounds/{fid}" if fid else None,
                    "description_preview": desc,
                }
            )
        print(
            json.dumps(
                {
                    "count": len(facilities),
                    "total_available": data.get("METADATA", {}).get("RESULTS", {}).get("TOTAL_COUNT"),
                    "facilities": facilities,
                },
                indent=2,
            )
        )
    except Exception as exc:
        fail(f"Recreation.gov RIDB campsites query failed: {exc}")


def main():
    parser = argparse.ArgumentParser(
        description="Scouting America Campout Logistics & Recreation.gov Campsite CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pack = sub.add_parser("packing-list", help="Generate Ten Essentials and seasonal/trip-specific packing list")
    p_pack.add_argument("--season", required=True, choices=["summer", "spring-fall", "winter"], help="Trip season")
    p_pack.add_argument("--type", required=True, choices=["car-camping", "backpacking", "high-adventure"], help="Campout type")
    p_pack.add_argument("--nights", type=int, default=2, help="Number of nights")
    p_pack.set_defaults(func=cmd_packing_list)

    p_menu = sub.add_parser("menu-budget", help="Generate patrol meal schedule, grocery quantities, and food budget")
    p_menu.add_argument("--scouts", type=int, required=True, help="Number of scouts")
    p_menu.add_argument("--adults", type=int, default=2, help="Number of adults")
    p_menu.add_argument("--nights", type=int, default=2, help="Number of nights")
    p_menu.add_argument("--budget-per-person", type=float, default=20.0, help="Target budget per person (USD)")
    p_menu.set_defaults(func=cmd_menu_budget)

    p_duty = sub.add_parser("duty-roster", help="Generate a balanced rotating patrol duty roster")
    p_duty.add_argument("--scouts", required=True, help="Comma-separated list of patrol scout names")
    p_duty.add_argument("--meals", type=int, default=4, help="Number of meals to schedule")
    p_duty.set_defaults(func=cmd_duty_roster)

    p_camp = sub.add_parser("campsites", help="Query Recreation.gov RIDB API for federal campgrounds")
    p_camp.add_argument("--state", default="", help="Two-letter US state code (e.g., KY, UT, CO)")
    p_camp.add_argument("--query", default="", help="Keyword query")
    p_camp.add_argument("--lat", type=float, default=None, help="Latitude for radius search")
    p_camp.add_argument("--lon", type=float, default=None, help="Longitude for radius search")
    p_camp.add_argument("--radius-miles", type=float, default=25.0, help="Search radius in miles (default 25)")
    p_camp.add_argument("--limit", type=int, default=10, help="Max results (1-50)")
    p_camp.set_defaults(func=cmd_campsites)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
