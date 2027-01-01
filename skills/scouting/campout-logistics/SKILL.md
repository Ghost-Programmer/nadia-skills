---
name: campout-logistics
description: Generates Scouting America seasonal packing lists (Ten Essentials + trip gear), scaled patrol meal plans and food budgets, balanced rotating patrol duty rosters, and queries the Recreation.gov RIDB API for federal campgrounds and campsites with map coordinates.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: scouting
  display-name: CampoutLogisticsSkill
allowed-tools: showMap setFlag executeSessionCommand storeBriefEntry searchMemory saveMemory getNadiaProperty setNadiaProperty
tools: [showMap, setFlag, executeSessionCommand, storeBriefEntry, searchMemory, saveMemory, getNadiaProperty, setNadiaProperty]
properties: [nadia.prop.recreationgov.apiKey]
---

# Campout Logistics & Recreation.gov Campsite Skill

This skill empowers `@Scoutmaster`, Quartermasters, Patrol Leaders, and Outdoor Coordinators to organize **Scouting America** campouts end-to-end—producing seasonal Ten Essentials packing checklists, scaled patrol menus and grocery budgets, fair rotating duty rosters, and live federal campground lookups via the **[Recreation.gov RIDB API](https://ridb.recreation.gov/docs)** plotted directly onto the Nadia World Map.

---

## Setup Instructions

### External App & Integration Setup

1. **World Map Viewer PF4J Plugin (`world-map-viewer`)** *(optional, for plotting campsites)*:
   - In Nadia, open **⚙️ System Settings ➔ Plugins** and ensure `world-map-viewer` is **STARTED / Enabled**.
2. **Python 3.10+ Runtime**:
   - Install Python 3.10+ on system `PATH` (uses Python standard library only; no `pip install` required).
   - **Bundled Script**: `~/.nadia/skills/scouting/campout-logistics/scripts/campout_planner.py`.
3. **Recreation.gov RIDB API Key (`nadia.prop.recreationgov.apiKey`)** *(required only for `campsites`)*:
   - Register for a free RIDB developer key at [Recreation.gov RIDB Developer Portal](https://ridb.recreation.gov/).
   - Open **⚙️ System Settings ➔ Properties** in Nadia and set `nadia.prop.recreationgov.apiKey=<your-ridb-key>` (or export `RECREATION_GOV_API_KEY`).
   - `packing-list`, `menu-budget`, and `duty-roster` work completely offline without any API key.

---

## 1. Core Operational Workflows

### 1.1 Generating Seasonal Packing Lists (`packing-list`)
Build a Scouting America Ten Essentials, personal clothing/sleep system, and patrol gear checklist tailored to season (`summer`, `spring-fall`, `winter`), trip style (`car-camping`, `backpacking`, `high-adventure`), and nights:

```bash
python ~/.nadia/skills/scouting/campout-logistics/scripts/campout_planner.py packing-list --season spring-fall --type backpacking --nights 2
```

### 1.2 Planning Patrol Menus & Scaled Grocery Budgets (`menu-budget`)
Generate a multi-day patrol meal schedule, scaled shopping list, and per-person food budget breakdown:

```bash
python ~/.nadia/skills/scouting/campout-logistics/scripts/campout_planner.py menu-budget --scouts 8 --adults 2 --nights 2 --budget-per-person 22.00
```

### 1.3 Building Rotating Patrol Duty Rosters (`duty-roster`)
Generate a balanced rotating duty roster across **Head Cook**, **Assistant Cook**, **Fire/Stove**, **Water/Cleanup**, and **Site/Sanitation** for every meal:

```bash
python ~/.nadia/skills/scouting/campout-logistics/scripts/campout_planner.py duty-roster --scouts "Scout A,Scout B,Scout C,Scout D,Scout E,Scout F" --meals 4
```

### 1.4 Searching Federal Campgrounds via Recreation.gov (`campsites`)
Search federal campgrounds by state, keyword, or latitude/longitude radius and return coordinates ready for World Map plotting:

```bash
python ~/.nadia/skills/scouting/campout-logistics/scripts/campout_planner.py campsites --state "KY" --query "campground" --limit 10
python ~/.nadia/skills/scouting/campout-logistics/scripts/campout_planner.py campsites --lat 37.8267 --lon -83.6285 --radius-miles 35 --limit 10
```

---

## 2. World Map & Safety Guidelines

1. **World Map Plotting**: After retrieving `campsites` results, call `showMap()` and plot reservable campgrounds with `setFlag(latitude, longitude, "green")`.
2. **Allergies & Dietary Verification**: Always verify food allergies (peanuts, tree nuts, gluten, dairy) and religious dietary requirements before finalizing a patrol menu.
3. **Bear & Food Storage**: Enforce bear-bagging, bear canisters, or locked vehicle food storage in bear country and apply Leave No Trace dishwashing (3-pot wash/rinse/sanitize method).
4. **Persist Troop Logistics**: Save favored campgrounds and proven patrol menus with `saveMemory`, and record reservation deadlines with `storeBriefEntry`.
