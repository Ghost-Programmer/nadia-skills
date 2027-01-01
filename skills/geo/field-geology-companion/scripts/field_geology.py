#!/usr/bin/env python3
"""
Deterministic Field Geology Companion CLI for Nadia.
Includes built-in ICS International Chronostratigraphic Chart, 3D structural geology calculator,
NOAA NCEI WMM magnetic declination lookup (optional nadia.prop.noaa.geomagApiKey), and outcrop log generator.
"""

import argparse
import datetime
import json
import math
import os
from pathlib import Path
import sys
import urllib.parse
import urllib.request

NOAA_DECLINATION_URL = "https://www.ngdc.noaa.gov/geomag-web/calculators/calculateDeclination"
USER_AGENT = "Nadia-Agent-FieldGeologyCompanion/1.0"

# ICS International Chronostratigraphic Chart (2023/2024 boundaries, ages in Ma, official ICS hex colors)
# Tuple format: (name, rank, base_ma, top_ma, color_hex, parent)
ICS_UNITS = [
    # --- EONS ---
    ("Hadean", "Eon", 4600.0, 4031.0, "#AE027E", None),
    ("Archean", "Eon", 4031.0, 2500.0, "#F0047F", None),
    ("Proterozoic", "Eon", 2500.0, 538.8, "#F73563", None),
    ("Phanerozoic", "Eon", 538.8, 0.0, "#9AD9DD", None),
    # --- ERAS ---
    ("Eoarchean", "Era", 4031.0, 3600.0, "#DA037F", "Archean"),
    ("Paleoarchean", "Era", 3600.0, 3200.0, "#F4449F", "Archean"),
    ("Mesoarchean", "Era", 3200.0, 2800.0, "#F768A9", "Archean"),
    ("Neoarchean", "Era", 2800.0, 2500.0, "#F99BC1", "Archean"),
    ("Paleoproterozoic", "Era", 2500.0, 1600.0, "#F74370", "Proterozoic"),
    ("Mesoproterozoic", "Era", 1600.0, 1000.0, "#FDB462", "Proterozoic"),
    ("Neoproterozoic", "Era", 1000.0, 538.8, "#FEB342", "Proterozoic"),
    ("Paleozoic", "Era", 538.8, 251.902, "#99C08D", "Phanerozoic"),
    ("Mesozoic", "Era", 251.902, 66.0, "#67C5CA", "Phanerozoic"),
    ("Cenozoic", "Era", 66.0, 0.0, "#F2F91D", "Phanerozoic"),
    # --- PERIODS (Proterozoic) ---
    ("Siderian", "Period", 2500.0, 2300.0, "#F74F7C", "Paleoproterozoic"),
    ("Rhyacian", "Period", 2300.0, 2050.0, "#F75B89", "Paleoproterozoic"),
    ("Orosirian", "Period", 2050.0, 1800.0, "#F76898", "Paleoproterozoic"),
    ("Statherian", "Period", 1800.0, 1600.0, "#F875A7", "Paleoproterozoic"),
    ("Calymmian", "Period", 1600.0, 1400.0, "#FDC07A", "Mesoproterozoic"),
    ("Ectasian", "Period", 1400.0, 1200.0, "#FDCC8A", "Mesoproterozoic"),
    ("Stenian", "Period", 1200.0, 1000.0, "#FED99A", "Mesoproterozoic"),
    ("Tonian", "Period", 1000.0, 720.0, "#FEBF4E", "Neoproterozoic"),
    ("Cryogenian", "Period", 720.0, 635.0, "#FECC5C", "Neoproterozoic"),
    ("Ediacaran", "Period", 635.0, 538.8, "#FED96A", "Neoproterozoic"),
    # --- PERIODS (Phanerozoic) ---
    ("Cambrian", "Period", 538.8, 485.4, "#7FA056", "Paleozoic"),
    ("Ordovician", "Period", 485.4, 443.8, "#009270", "Paleozoic"),
    ("Silurian", "Period", 443.8, 419.2, "#B3E1B6", "Paleozoic"),
    ("Devonian", "Period", 419.2, 358.9, "#CB8C37", "Paleozoic"),
    ("Carboniferous", "Period", 358.9, 298.9, "#67A599", "Paleozoic"),
    ("Mississippian", "Subperiod", 358.9, 323.2, "#678F66", "Carboniferous"),
    ("Pennsylvanian", "Subperiod", 323.2, 298.9, "#99C2B5", "Carboniferous"),
    ("Permian", "Period", 298.9, 251.902, "#F04028", "Paleozoic"),
    ("Triassic", "Period", 251.902, 201.4, "#812B92", "Mesozoic"),
    ("Jurassic", "Period", 201.4, 145.0, "#34B2C9", "Mesozoic"),
    ("Cretaceous", "Period", 145.0, 66.0, "#7FC64E", "Mesozoic"),
    ("Paleogene", "Period", 66.0, 23.03, "#FD9A52", "Cenozoic"),
    ("Neogene", "Period", 23.03, 2.58, "#FFE619", "Cenozoic"),
    ("Quaternary", "Period", 2.58, 0.0, "#F9F97F", "Cenozoic"),
    # --- EPOCHS ---
    ("Terreneuvian", "Epoch", 538.8, 521.0, "#8CB06C", "Cambrian"),
    ("Cambrian Series 2", "Epoch", 521.0, 509.0, "#99C078", "Cambrian"),
    ("Miaolingian", "Epoch", 509.0, 497.0, "#A6CF86", "Cambrian"),
    ("Furongian", "Epoch", 497.0, 485.4, "#B3E095", "Cambrian"),
    ("Lower Ordovician", "Epoch", 485.4, 470.0, "#1A9D6F", "Ordovician"),
    ("Middle Ordovician", "Epoch", 470.0, 458.4, "#4DB47E", "Ordovician"),
    ("Upper Ordovician", "Epoch", 458.4, 443.8, "#7FCA93", "Ordovician"),
    ("Llandovery", "Epoch", 443.8, 433.4, "#99D7B3", "Silurian"),
    ("Wenlock", "Epoch", 433.4, 427.4, "#B3E1C2", "Silurian"),
    ("Ludlow", "Epoch", 427.4, 423.0, "#BFE6CF", "Silurian"),
    ("Pridoli", "Epoch", 423.0, 419.2, "#E6F5E1", "Silurian"),
    ("Lower Devonian", "Epoch", 419.2, 393.3, "#E5AC4D", "Devonian"),
    ("Middle Devonian", "Epoch", 393.3, 382.7, "#F1C868", "Devonian"),
    ("Upper Devonian", "Epoch", 382.7, 358.9, "#F1E19D", "Devonian"),
    ("Lower Mississippian", "Epoch", 358.9, 346.7, "#80AB6C", "Mississippian"),
    ("Middle Mississippian", "Epoch", 346.7, 330.9, "#99B46C", "Mississippian"),
    ("Upper Mississippian", "Epoch", 330.9, 323.2, "#B3BE6C", "Mississippian"),
    ("Lower Pennsylvanian", "Epoch", 323.2, 315.2, "#8CBEB4", "Pennsylvanian"),
    ("Middle Pennsylvanian", "Epoch", 315.2, 307.0, "#A6C7B7", "Pennsylvanian"),
    ("Upper Pennsylvanian", "Epoch", 307.0, 298.9, "#BFD0BA", "Pennsylvanian"),
    ("Cisuralian", "Epoch", 298.9, 273.01, "#EF5845", "Permian"),
    ("Guadalupian", "Epoch", 273.01, 259.51, "#FB745C", "Permian"),
    ("Lopingian", "Epoch", 259.51, 251.902, "#FBA794", "Permian"),
    ("Lower Triassic", "Epoch", 251.902, 247.2, "#983999", "Triassic"),
    ("Middle Triassic", "Epoch", 247.2, 237.0, "#B168B1", "Triassic"),
    ("Upper Triassic", "Epoch", 237.0, 201.4, "#BD8CC3", "Triassic"),
    ("Lower Jurassic", "Epoch", 201.4, 174.7, "#42AED0", "Jurassic"),
    ("Middle Jurassic", "Epoch", 174.7, 161.5, "#80CFD8", "Jurassic"),
    ("Upper Jurassic", "Epoch", 161.5, 145.0, "#B3E3EE", "Jurassic"),
    ("Lower Cretaceous", "Epoch", 145.0, 100.5, "#8CCD57", "Cretaceous"),
    ("Upper Cretaceous", "Epoch", 100.5, 66.0, "#A6D84A", "Cretaceous"),
    ("Paleocene", "Epoch", 66.0, 56.0, "#FDA75F", "Paleogene"),
    ("Eocene", "Epoch", 56.0, 33.9, "#FDB46C", "Paleogene"),
    ("Oligocene", "Epoch", 33.9, 23.03, "#FDC07A", "Paleogene"),
    ("Miocene", "Epoch", 23.03, 5.333, "#FFFF00", "Neogene"),
    ("Pliocene", "Epoch", 5.333, 2.58, "#FFFF99", "Neogene"),
    ("Pleistocene", "Epoch", 2.58, 0.0117, "#FFF2AE", "Quaternary"),
    ("Holocene", "Epoch", 0.0117, 0.0, "#FEF2E0", "Quaternary"),
    # --- AGES / STAGES ---
    ("Fortunian", "Age", 538.8, 529.0, "#99B575", "Terreneuvian"),
    ("Cambrian Stage 2", "Age", 529.0, 521.0, "#A6BA80", "Terreneuvian"),
    ("Cambrian Stage 3", "Age", 521.0, 514.0, "#A6C583", "Cambrian Series 2"),
    ("Cambrian Stage 4", "Age", 514.0, 509.0, "#B3CA8E", "Cambrian Series 2"),
    ("Wuliuan", "Age", 509.0, 504.5, "#B3D492", "Miaolingian"),
    ("Drumian", "Age", 504.5, 500.5, "#BFD99D", "Miaolingian"),
    ("Guzhangian", "Age", 500.5, 497.0, "#CCDFAA", "Miaolingian"),
    ("Paibian", "Age", 497.0, 494.0, "#CCEBAE", "Furongian"),
    ("Jiangshanian", "Age", 494.0, 489.5, "#D9F0BB", "Furongian"),
    ("Cambrian Stage 10", "Age", 489.5, 485.4, "#E6F5C9", "Furongian"),
    ("Tremadocian", "Age", 485.4, 477.7, "#33A97E", "Lower Ordovician"),
    ("Floian", "Age", 477.7, 470.0, "#41B087", "Lower Ordovician"),
    ("Dapingian", "Age", 470.0, 467.3, "#66C092", "Middle Ordovician"),
    ("Darriwilian", "Age", 467.3, 458.4, "#74C69C", "Middle Ordovician"),
    ("Sandbian", "Age", 458.4, 453.0, "#8CD094", "Upper Ordovician"),
    ("Katian", "Age", 453.0, 445.2, "#9AD69F", "Upper Ordovician"),
    ("Hirnantian", "Age", 445.2, 443.8, "#A6DBAB", "Upper Ordovician"),
    ("Rhuddanian", "Age", 443.8, 440.8, "#A6DCB5", "Llandovery"),
    ("Aeronian", "Age", 440.8, 438.5, "#B3E1C2", "Llandovery"),
    ("Telychian", "Age", 438.5, 433.4, "#BFE6CF", "Llandovery"),
    ("Sheinwoodian", "Age", 433.4, 430.5, "#BFE6C3", "Wenlock"),
    ("Homerian", "Age", 430.5, 427.4, "#CCEBD1", "Wenlock"),
    ("Gorstian", "Age", 427.4, 425.6, "#CCECDD", "Ludlow"),
    ("Ludfordian", "Age", 425.6, 423.0, "#D9F0DF", "Ludlow"),
    ("Lochkovian", "Age", 419.2, 410.8, "#E5B75A", "Lower Devonian"),
    ("Pragian", "Age", 410.8, 407.6, "#E5C468", "Lower Devonian"),
    ("Emsian", "Age", 407.6, 393.3, "#E5D07B", "Lower Devonian"),
    ("Eifelian", "Age", 393.3, 387.7, "#F1D576", "Middle Devonian"),
    ("Givetian", "Age", 387.7, 382.7, "#F1E185", "Middle Devonian"),
    ("Frasnian", "Age", 382.7, 372.2, "#F2EDAD", "Upper Devonian"),
    ("Famennian", "Age", 372.2, 358.9, "#F2EDC5", "Upper Devonian"),
    ("Tournaisian", "Age", 358.9, 346.7, "#8CB06C", "Lower Mississippian"),
    ("Visean", "Age", 346.7, 330.9, "#A6B96C", "Middle Mississippian"),
    ("Serpukhovian", "Age", 330.9, 323.2, "#BFC26B", "Upper Mississippian"),
    ("Bashkirian", "Age", 323.2, 315.2, "#99C2B5", "Lower Pennsylvanian"),
    ("Moscovian", "Age", 315.2, 307.0, "#B3CBB9", "Middle Pennsylvanian"),
    ("Kasimovian", "Age", 307.0, 303.7, "#BFD0C5", "Upper Pennsylvanian"),
    ("Gzhelian", "Age", 303.7, 298.9, "#CCD4C7", "Upper Pennsylvanian"),
    ("Asselian", "Age", 298.9, 293.52, "#E36350", "Cisuralian"),
    ("Sakmarian", "Age", 293.52, 290.1, "#E36F5C", "Cisuralian"),
    ("Artinskian", "Age", 290.1, 283.5, "#E37B68", "Cisuralian"),
    ("Kungurian", "Age", 283.5, 273.01, "#E38776", "Cisuralian"),
    ("Roadian", "Age", 273.01, 266.9, "#FB8069", "Guadalupian"),
    ("Wordian", "Age", 266.9, 264.28, "#FB8D76", "Guadalupian"),
    ("Capitanian", "Age", 264.28, 259.51, "#FB9A85", "Guadalupian"),
    ("Wuchiapingian", "Age", 259.51, 254.14, "#FCB4A2", "Lopingian"),
    ("Changhsingian", "Age", 254.14, 251.902, "#FCC0B2", "Lopingian"),
    ("Induan", "Age", 251.902, 251.2, "#A4469F", "Lower Triassic"),
    ("Olenekian", "Age", 251.2, 247.2, "#B051A5", "Lower Triassic"),
    ("Anisian", "Age", 247.2, 242.0, "#BC75B7", "Middle Triassic"),
    ("Ladinian", "Age", 242.0, 237.0, "#C983BF", "Middle Triassic"),
    ("Carnian", "Age", 237.0, 227.0, "#C99BC8", "Upper Triassic"),
    ("Norian", "Age", 227.0, 208.5, "#D6AAD3", "Upper Triassic"),
    ("Rhaetian", "Age", 208.5, 201.4, "#E3B9DB", "Upper Triassic"),
    ("Hettangian", "Age", 201.4, 199.5, "#4EB3D3", "Lower Jurassic"),
    ("Sinemurian", "Age", 199.5, 192.9, "#67BCD8", "Lower Jurassic"),
    ("Pliensbachian", "Age", 192.9, 184.2, "#80C5DD", "Lower Jurassic"),
    ("Toarcian", "Age", 184.2, 174.7, "#99CEE3", "Lower Jurassic"),
    ("Aalenian", "Age", 174.7, 170.9, "#9AD9DD", "Middle Jurassic"),
    ("Bajocian", "Age", 170.9, 168.2, "#A6DDE0", "Middle Jurassic"),
    ("Bathonian", "Age", 168.2, 165.3, "#B3E2E3", "Middle Jurassic"),
    ("Callovian", "Age", 165.3, 161.5, "#BFE7E5", "Middle Jurassic"),
    ("Oxfordian", "Age", 161.5, 154.8, "#BFE7F1", "Upper Jurassic"),
    ("Kimmeridgian", "Age", 154.8, 149.2, "#CCECF4", "Upper Jurassic"),
    ("Tithonian", "Age", 149.2, 145.0, "#D9F1F7", "Upper Jurassic"),
    ("Berriasian", "Age", 145.0, 139.8, "#8CCD60", "Lower Cretaceous"),
    ("Valanginian", "Age", 139.8, 132.6, "#99D36A", "Lower Cretaceous"),
    ("Hauterivian", "Age", 132.6, 125.77, "#A6D975", "Lower Cretaceous"),
    ("Barremian", "Age", 125.77, 121.4, "#B3DF7F", "Lower Cretaceous"),
    ("Aptian", "Age", 121.4, 113.0, "#BFE48A", "Lower Cretaceous"),
    ("Albian", "Age", 113.0, 100.5, "#CCEA97", "Lower Cretaceous"),
    ("Cenomanian", "Age", 100.5, 93.9, "#B3DE53", "Upper Cretaceous"),
    ("Turonian", "Age", 93.9, 89.8, "#BFE35D", "Upper Cretaceous"),
    ("Coniacian", "Age", 89.8, 86.3, "#CCE968", "Upper Cretaceous"),
    ("Santonian", "Age", 86.3, 83.6, "#D9EF74", "Upper Cretaceous"),
    ("Campanian", "Age", 83.6, 72.1, "#E6F47F", "Upper Cretaceous"),
    ("Maastrichtian", "Age", 72.1, 66.0, "#F2FA8C", "Upper Cretaceous"),
    ("Danian", "Age", 66.0, 61.6, "#FDB462", "Paleocene"),
    ("Selandian", "Age", 61.6, 59.2, "#FEBF65", "Paleocene"),
    ("Thanetian", "Age", 59.2, 56.0, "#FDBF6F", "Paleocene"),
    ("Ypresian", "Age", 56.0, 47.8, "#FCA773", "Eocene"),
    ("Lutetian", "Age", 47.8, 41.2, "#FCB482", "Eocene"),
    ("Bartonian", "Age", 41.2, 37.71, "#FDC091", "Eocene"),
    ("Priabonian", "Age", 37.71, 33.9, "#FDCDA1", "Eocene"),
    ("Rupelian", "Age", 33.9, 27.82, "#FED99A", "Oligocene"),
    ("Chattian", "Age", 27.82, 23.03, "#FEE6AA", "Oligocene"),
    ("Aquitanian", "Age", 23.03, 20.44, "#FFFF33", "Miocene"),
    ("Burdigalian", "Age", 20.44, 15.98, "#FFFF41", "Miocene"),
    ("Langhian", "Age", 15.98, 13.82, "#FFFF4D", "Miocene"),
    ("Serravallian", "Age", 13.82, 11.63, "#FFFF59", "Miocene"),
    ("Tortonian", "Age", 11.63, 7.246, "#FFFF66", "Miocene"),
    ("Messinian", "Age", 7.246, 5.333, "#FFFF73", "Miocene"),
    ("Zanclean", "Age", 5.333, 3.6, "#FFFFB3", "Pliocene"),
    ("Piacenzian", "Age", 3.6, 2.58, "#FFFFBF", "Pliocene"),
    ("Gelasian", "Age", 2.58, 1.8, "#FFEDB3", "Pleistocene"),
    ("Calabrian", "Age", 1.8, 0.774, "#FFF2BA", "Pleistocene"),
    ("Chibanian", "Age", 0.774, 0.129, "#FFF2C7", "Pleistocene"),
    ("Upper Pleistocene", "Age", 0.129, 0.0117, "#FFF2D3", "Pleistocene"),
    ("Greenlandian", "Age", 0.0117, 0.0082, "#FEF2EC", "Holocene"),
    ("Northgrippian", "Age", 0.0082, 0.0042, "#FEF2F2", "Holocene"),
    ("Meghalayan", "Age", 0.0042, 0.0, "#FEF6F2", "Holocene"),
]

RANK_ORDER = {"Eon": 0, "Era": 1, "Period": 2, "Subperiod": 3, "Epoch": 4, "Age": 5}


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


def unit_to_dict(u: tuple) -> dict:
    name, rank, base_ma, top_ma, color, parent = u
    return {
        "name": name,
        "rank": rank,
        "base_ma": base_ma,
        "top_ma": top_ma,
        "duration_myr": round(base_ma - top_ma, 4),
        "ics_color": color,
        "parent": parent,
    }


def cmd_timescale(args):
    if args.ma is None and not args.query and not args.rank:
        # Return summary of all Eons, Eras, and Periods
        overview = [unit_to_dict(u) for u in ICS_UNITS if u[1] in ("Eon", "Era", "Period")]
        print(
            json.dumps(
                {
                    "chart": "ICS International Chronostratigraphic Chart",
                    "mode": "overview",
                    "count": len(overview),
                    "intervals": overview,
                },
                indent=2,
            )
        )
        return

    if args.ma is not None:
        ma = args.ma
        if ma < 0.0 or ma > 4600.0:
            print(json.dumps({"error": "Age --ma must be between 0.0 and 4600.0 Ma."}))
            sys.exit(1)
        enclosing = [
            unit_to_dict(u)
            for u in ICS_UNITS
            if u[2] >= ma >= u[3] and (not args.rank or u[1].lower() == args.rank.lower())
        ]
        enclosing.sort(key=lambda d: RANK_ORDER.get(d["rank"], 99))
        print(
            json.dumps(
                {
                    "chart": "ICS International Chronostratigraphic Chart",
                    "age_ma": ma,
                    "hierarchy": enclosing,
                },
                indent=2,
            )
        )
        return

    needle = args.query.strip().lower()
    rank_filter = args.rank.strip().lower()
    by_name = {u[0]: u for u in ICS_UNITS}

    matches = []
    for u in ICS_UNITS:
        if rank_filter and u[1].lower() != rank_filter:
            continue
        if needle and needle not in u[0].lower():
            continue
        item = unit_to_dict(u)
        # Walk parent chain
        chain = []
        p = u[5]
        while p and p in by_name:
            chain.append(p)
            p = by_name[p][5]
        item["ancestors"] = list(reversed(chain))
        item["children"] = [c[0] for c in ICS_UNITS if c[5] == u[0]]
        matches.append(item)

    print(
        json.dumps(
            {
                "chart": "ICS International Chronostratigraphic Chart",
                "query": args.query or None,
                "rank_filter": args.rank or None,
                "count": len(matches),
                "intervals": matches,
            },
            indent=2,
        )
    )


def azimuth_to_quadrant_strike(az: float) -> str:
    az = az % 360.0
    if az <= 90.0:
        return f"N {az:.1f}° E"
    if az <= 180.0:
        return f"S {180.0 - az:.1f}° E"
    if az <= 270.0:
        return f"S {az - 180.0:.1f}° W"
    return f"N {360.0 - az:.1f}° W"


def azimuth_to_compass8(az: float) -> str:
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[int(((az % 360.0) + 22.5) // 45.0) % 8]


def cmd_structural(args):
    strike = args.strike % 360.0
    dip = args.dip
    if not (0.0 <= dip <= 90.0):
        print(json.dumps({"error": "Dip angle must be between 0 and 90 degrees."}))
        sys.exit(1)

    dip_dir = (strike + 90.0) % 360.0
    dip_quad = azimuth_to_compass8(dip_dir)
    pole_trend = (dip_dir + 180.0) % 360.0
    pole_plunge = 90.0 - dip

    result = {
        "input": {
            "strike_rhr_deg": round(strike, 2),
            "dip_deg": round(dip, 2),
            "traverse_azimuth_deg": round(args.traverse_azimuth % 360.0, 2) if args.traverse_azimuth is not None else None,
            "ground_slope_deg": round(args.slope, 2),
            "horizontal_distance_m": args.horizontal_dist,
        },
        "attitude": {
            "rhr_notation": f"{strike:05.1f}/{dip:04.1f}",
            "quadrant_notation": f"{azimuth_to_quadrant_strike(strike)}, {dip:.1f}° {dip_quad}",
            "dip_direction_deg": round(dip_dir, 2),
            "dip_direction_compass": dip_quad,
            "pole_to_plane": {
                "trend_deg": round(pole_trend, 2),
                "plunge_deg": round(pole_plunge, 2),
            },
        },
    }

    if args.traverse_azimuth is not None:
        alpha = args.traverse_azimuth % 360.0
        # Acute angle between strike line and traverse azimuth
        raw_delta = abs(alpha - strike) % 180.0
        acute_delta = min(raw_delta, 180.0 - raw_delta)
        dip_rad = math.radians(dip)
        delta_rad = math.radians(acute_delta)

        if abs(dip - 90.0) < 1e-6:
            apparent_dip_deg = 90.0 if acute_delta > 1e-6 else 0.0
        else:
            apparent_dip_deg = math.degrees(math.atan(math.tan(dip_rad) * math.sin(delta_rad)))

        # Sign of apparent dip along traverse direction (positive if plunging down in traverse direction)
        cos_beta = math.cos(math.radians(alpha - dip_dir))
        if abs(cos_beta) < 1e-9:
            apparent_dir = "horizontal (parallel to strike)"
        elif cos_beta > 0:
            apparent_dir = f"dips toward {alpha:.1f}° ({azimuth_to_compass8(alpha)})"
        else:
            opp = (alpha + 180.0) % 360.0
            apparent_dir = f"dips toward {opp:.1f}° ({azimuth_to_compass8(opp)}, opposite traverse)"

        result["apparent_dip"] = {
            "traverse_azimuth_deg": round(alpha, 2),
            "acute_angle_to_strike_deg": round(acute_delta, 2),
            "apparent_dip_deg": round(apparent_dip_deg, 2),
            "direction": apparent_dir,
        }

    if args.horizontal_dist is not None:
        if args.horizontal_dist < 0:
            print(json.dumps({"error": "--horizontal-dist must be non-negative."}))
            sys.exit(1)
        # Default traverse azimuth to dip direction if omitted
        alpha = (args.traverse_azimuth % 360.0) if args.traverse_azimuth is not None else dip_dir
        dip_rad = math.radians(dip)
        beta_rad = math.radians(alpha - dip_dir)
        slope_rad = math.radians(args.slope)

        # Upward unit normal to bedding plane: n = (sin(d)*sin(dd), sin(d)*cos(dd), cos(d))
        # Traverse vector for horizontal distance L and slope sigma: v = (L*sin(a), L*cos(a), L*tan(sigma))
        # v · n = L * (sin(d)*cos(a - dd) + cos(d)*tan(sigma))
        signed_thickness = args.horizontal_dist * (
            math.sin(dip_rad) * math.cos(beta_rad) + math.cos(dip_rad) * math.tan(slope_rad)
        )
        true_thickness = abs(signed_thickness)
        slope_dist = args.horizontal_dist / math.cos(slope_rad) if abs(math.cos(slope_rad)) > 1e-6 else None
        vert_thickness = (true_thickness / math.cos(dip_rad)) if dip < 89.5 else None

        result["stratigraphic_thickness"] = {
            "traverse_azimuth_used_deg": round(alpha, 2),
            "horizontal_distance_m": round(args.horizontal_dist, 2),
            "slope_distance_m": round(slope_dist, 2) if slope_dist is not None else None,
            "ground_slope_deg": round(args.slope, 2),
            "true_thickness_m": round(true_thickness, 3),
            "vertical_drill_thickness_m": round(vert_thickness, 3) if vert_thickness is not None else None,
            "stratigraphic_direction": (
                "up-section (older to younger)" if signed_thickness > 0 else ("down-section (younger to older)" if signed_thickness < 0 else "along bedding plane")
            ),
        }

    print(json.dumps(result, indent=2))


def cmd_declination(args):
    if args.date:
        try:
            dt = datetime.datetime.strptime(args.date, "%Y-%m-%d").date()
        except ValueError:
            print(json.dumps({"error": "Invalid --date format. Use YYYY-MM-DD (e.g., 2026-06-15)."}))
            sys.exit(1)
    else:
        dt = datetime.datetime.now(datetime.timezone.utc).date()

    api_key = load_nadia_property("nadia.prop.noaa.geomagApiKey", "NOAA_GEOMAG_API_KEY")
    if not api_key:
        print(
            json.dumps(
                {
                    "status": "api_key_required",
                    "latitude": args.lat,
                    "longitude": args.lon,
                    "date": dt.isoformat(),
                    "message": (
                        "Live NOAA NCEI WMM API requires property nadia.prop.noaa.geomagApiKey "
                        "in ~/.nadia/nadia.properties (or NOAA_GEOMAG_API_KEY env var)."
                    ),
                    "setup_url": "https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml",
                    "compass_rules": {
                        "formula": "True Azimuth = Magnetic Azimuth + Declination (East positive, West negative)",
                        "mnemonic": "East is Least (subtract East declination to get magnetic from true); West is Best (add West declination).",
                        "brunton_setting": "Set East declination clockwise (east of index pin); set West declination counterclockwise (west of index pin).",
                    },
                },
                indent=2,
            )
        )
        return

    params = {
        "lat1": f"{args.lat:.5f}",
        "lon1": f"{args.lon:.5f}",
        "model": "WMM",
        "startYear": str(dt.year),
        "startMonth": str(dt.month),
        "startDay": str(dt.day),
        "resultFormat": "json",
        "key": api_key,
    }
    url = f"{NOAA_DECLINATION_URL}?{urllib.parse.urlencode(params)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        results = data.get("result", [])
        first = results[0] if results else {}
        decl = first.get("declination")
        direction = "East" if (decl is not None and float(decl) >= 0) else "West"
        print(
            json.dumps(
                {
                    "status": "ok",
                    "model": data.get("model", "WMM"),
                    "latitude": args.lat,
                    "longitude": args.lon,
                    "date": dt.isoformat(),
                    "declination_deg": decl,
                    "declination_direction": direction if decl is not None else None,
                    "annual_change_deg_per_yr": first.get("declination_sv"),
                    "uncertainty_deg": first.get("declination_uncertainty"),
                    "compass_rule": "True Azimuth = Magnetic Azimuth + Declination (East +, West -)",
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"NOAA NCEI geomagnetic declination query failed: {exc}"}))
        sys.exit(1)


def cmd_outcrop_log(args):
    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    coords_str = (
        f"{args.lat:.5f}, {args.lon:.5f}"
        if (args.lat is not None and args.lon is not None)
        else "Not recorded"
    )

    attitude_str = "Not measured"
    dip_dir_str = "—"
    if args.strike is not None and args.dip is not None:
        strike = args.strike % 360.0
        dip_dir = (strike + 90.0) % 360.0
        dip_quad = azimuth_to_compass8(dip_dir)
        attitude_str = f"{strike:05.1f}/{args.dip:04.1f} RHR ({azimuth_to_quadrant_strike(strike)}, {args.dip:.1f}° {dip_quad})"
        dip_dir_str = f"{dip_dir:.1f}° ({dip_quad})"
    elif args.strike is not None:
        attitude_str = f"Strike {args.strike % 360.0:05.1f}° (dip not recorded)"

    lines = [
        f"## Field Outcrop Log: {args.site}",
        "",
        "| Field | Observation |",
        "|---|---|",
        f"| **Timestamp (UTC)** | {now_utc} |",
        f"| **Coordinates (WGS84)** | {coords_str} |",
        f"| **Formation / Unit** | {args.formation or 'Unspecified'} |",
        f"| **Geologic Age** | {args.age or 'Unspecified'} |",
        f"| **Lithology** | {args.lithology or 'Unspecified'} |",
        f"| **Bedding / Foliation Attitude** | {attitude_str} |",
        f"| **Dip Direction** | {dip_dir_str} |",
        f"| **Observer / Collector** | {args.collector or 'Field Geologist'} |",
        "",
        "### Field Description & Structural Notes",
        args.notes or "_No additional field notes recorded._",
        "",
        "### Standard Hand-Lens & Field Checklist",
        "- [ ] Grain size, sorting, rounding, and matrix/cement recorded",
        "- [ ] Fresh vs. weathered color noted",
        "- [ ] Sedimentary structures / metamorphic foliation / cross-cutting relations sketched",
        "- [ ] Acid (10% HCl) & Mohs scratch test performed",
        "- [ ] Scale photo taken with north arrow / rock hammer",
    ]
    md = "\n".join(lines)
    print(
        json.dumps(
            {
                "site": args.site,
                "timestamp_utc": now_utc,
                "latitude": args.lat,
                "longitude": args.lon,
                "formation": args.formation or None,
                "age": args.age or None,
                "lithology": args.lithology or None,
                "strike_rhr_deg": args.strike % 360.0 if args.strike is not None else None,
                "dip_deg": args.dip,
                "attitude_summary": attitude_str,
                "notes": args.notes or None,
                "markdown": md,
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(description="Deterministic Field Geology Companion CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ts = sub.add_parser("timescale", help="Lookup ICS International Chronostratigraphic Chart by name or Ma age")
    p_ts.add_argument("--query", default="", help="Interval name substring (e.g., Devonian, Jurassic, Meghalayan)")
    p_ts.add_argument("--ma", type=float, default=None, help="Numeric age in millions of years ago (0.0 - 4600.0)")
    p_ts.add_argument("--rank", default="", help="Filter by rank (Eon, Era, Period, Subperiod, Epoch, Age)")
    p_ts.set_defaults(func=cmd_timescale)

    p_st = sub.add_parser("structural", help="Compute right-hand rule dip direction, apparent dip, and true thickness")
    p_st.add_argument("--strike", type=float, required=True, help="Strike azimuth (0-360, Right-Hand Rule)")
    p_st.add_argument("--dip", type=float, required=True, help="True dip angle (0-90 degrees)")
    p_st.add_argument("--traverse-azimuth", type=float, default=None, help="Cross-section / traverse azimuth (0-360)")
    p_st.add_argument("--slope", type=float, default=0.0, help="Ground slope along traverse in degrees (+ uphill, - downhill)")
    p_st.add_argument("--horizontal-dist", type=float, default=None, help="Horizontal traverse distance across bed (meters)")
    p_st.set_defaults(func=cmd_structural)

    p_dec = sub.add_parser("declination", help="Query NOAA NCEI WMM magnetic declination for Brunton compass")
    p_dec.add_argument("--lat", type=float, required=True, help="Latitude (WGS84)")
    p_dec.add_argument("--lon", type=float, required=True, help="Longitude (WGS84)")
    p_dec.add_argument("--date", default="", help="Date in YYYY-MM-DD format (default: today UTC)")
    p_dec.set_defaults(func=cmd_declination)

    p_log = sub.add_parser("outcrop-log", help="Generate a standardized Markdown field outcrop log card")
    p_log.add_argument("--site", required=True, help="Outcrop station name or ID")
    p_log.add_argument("--lat", type=float, default=None, help="Latitude (WGS84)")
    p_log.add_argument("--lon", type=float, default=None, help="Longitude (WGS84)")
    p_log.add_argument("--formation", default="", help="Geologic formation or map unit name")
    p_log.add_argument("--age", default="", help="Geologic period/epoch/age")
    p_log.add_argument("--lithology", default="", help="Rock type / lithologic description")
    p_log.add_argument("--strike", type=float, default=None, help="Strike azimuth (0-360, Right-Hand Rule)")
    p_log.add_argument("--dip", type=float, default=None, help="Dip angle (0-90 degrees)")
    p_log.add_argument("--notes", default="", help="Field observations and structural notes")
    p_log.add_argument("--collector", default="", help="Field observer name")
    p_log.set_defaults(func=cmd_outcrop_log)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
