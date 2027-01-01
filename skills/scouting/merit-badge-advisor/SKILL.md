---
name: merit-badge-advisor
description: Searches the Scouting America merit badge catalog, audits all 14 Eagle-required merit badge categories (including choice groups) and 21-badge / Eagle Palm totals, and clusters scouts into optimal troop merit badge clinic cohorts.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: scouting
  display-name: MeritBadgeAdvisorSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Merit Badge Advisor & Cohort Planner Skill

This skill equips `@Scoutmaster`, merit badge counselors, and troop advancement chairs with a structured **Scouting America** merit badge knowledge base covering all **14 Eagle-required merit badge categories** (18 individual option badges) and 45+ popular elective badges. It deterministically audits Eagle slot completion, counts extra choice-group badges as electives, computes Eagle Palm counts, and recommends high-impact troop merit badge cohorts.

---

## Setup Instructions

### Runtime & Dependencies

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ and ensure `python` is on system `PATH`:
    - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
    - **macOS**: `brew install python`
    - **Linux**: `sudo apt install python3`
  - Uses Python's standard library only (zero `pip install` packages required).
- **Offline Ready**: Works completely offline with no API keys (`properties: []`).
- **Bundled Script**: `~/.nadia/skills/scouting/merit-badge-advisor/scripts/badge_matcher.py`
- **Bundled Reference**: `~/.nadia/skills/scouting/merit-badge-advisor/references/merit_badges_catalog.json`

---

## 1. Core Operational Workflows

### 1.1 Filtering & Exploring Merit Badges (`list`)
List Eagle-required badges, outdoor-friendly badges, time-gated badges (such as 90-day Family Life or 13-week Personal Management), or filter by category:

```bash
python ~/.nadia/skills/scouting/merit-badge-advisor/scripts/badge_matcher.py list --eagle-only
python ~/.nadia/skills/scouting/merit-badge-advisor/scripts/badge_matcher.py list --outdoor-only --category "Outdoor & Aquatics"
python ~/.nadia/skills/scouting/merit-badge-advisor/scripts/badge_matcher.py list --time-gated
```

### 1.2 Looking Up Badge Details & Prerequisites (`info`)
Inspect prerequisites, time-gated durations, Eagle slot mapping, and typical difficulty for any badge:

```bash
python ~/.nadia/skills/scouting/merit-badge-advisor/scripts/badge_matcher.py info --badge "Emergency Preparedness"
```

### 1.3 Auditing 14 Eagle Slots, Electives & Eagle Palms (`eagle-audit`)
Deterministically verify which of the 14 Eagle-required slots are satisfied (correctly handling the 3 choice groups: `Swimming/Hiking/Cycling`, `Emergency Preparedness/Lifesaving`, and `Environmental Science/Sustainability`), credit duplicate choice-group badges as electives, and compute Eagle Palms beyond 21:

```bash
python ~/.nadia/skills/scouting/merit-badge-advisor/scripts/badge_matcher.py eagle-audit --earned "First Aid,Camping,Swimming,Hiking,Cooking,Communication,Archery,Chess"
```

### 1.4 Planning Troop Merit Badge Clinic Cohorts (`troop-cohorts`)
Analyze a JSON roster of scouts and their earned/partial badges to group youth into high-synergy troop counselor clinics prioritized by Eagle requirement and cohort size:

```bash
python ~/.nadia/skills/scouting/merit-badge-advisor/scripts/badge_matcher.py troop-cohorts --input ./troop_badges.json
```

Expected JSON input format (either an object with `"scouts"` or a top-level list):
```json
{
  "scouts": [
    {"name": "Scout A", "earned": ["First Aid", "Swimming"], "partials": ["Camping"]},
    {"name": "Scout B", "earned": ["First Aid"], "partials": ["Cooking"]}
  ]
}
```

---

## 2. Bundled Resources

- **`references/merit_badges_catalog.json`**: Curated catalog of 60+ Scouting America merit badges with `category`, `eagle_required`, `eagle_group`, `outdoor_friendly`, `time_gated_days`, `prerequisites`, and `typical_difficulty`.

---

## 3. Advancement & Presentation Guidelines

1. **Blue Card & Registered Counselor Policy**: Remind scouts to obtain Scoutmaster approval (Blue Card / Scoutbook connection) and work with a **registered Merit Badge Counselor** while following Two-Deep Leadership / Safeguarding Youth guidelines.
2. **Start Time-Gated Badges Early**: Highlight `Personal Fitness` (84 days), `Family Life` (90 days), `Personal Management` (91 days), and `Camping` (20 nights) early in a Star or Life Scout's roadmap.
3. **Memory & Brief Integration**: Save troop clinic priorities with `saveMemory` and log counselor outreach TODOs using `storeBriefEntry`.
