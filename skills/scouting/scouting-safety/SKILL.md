---
name: scouting-safety
description: Audits Scouting America outings against Guide to Safe Scouting rules (YPT/Two-Deep Leadership, SAFE Checklist, Safe Swim Defense, Safety Afloat, AHMR Parts A/B/C), computes NOAA Heat Index and Wind Chill risk tiers, and verifies 12-month medical form expirations.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: scouting
  display-name: ScoutingSafetySkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Scouting Safety & Guide to Safe Scouting Skill

This skill empowers `@Scoutmaster`, adult leaders, and troop safety/medical coordinators to verify **Scouting America** outings against the *Guide to Safe Scouting*, Safeguarding Youth / Youth Protection (YPT) standards, the **SAFE Checklist**, **Safe Swim Defense**, **Safety Afloat**, NOAA hazardous weather thresholds, and **Annual Health & Medical Record (AHMR)** expiration rules.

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
- **Bundled Script**: `~/.nadia/skills/scouting/scouting-safety/scripts/safety_checklist.py`
- **Bundled Reference**: `~/.nadia/skills/scouting/scouting-safety/references/guide_to_safe_scouting.md`

---

## 1. Core Operational Workflows

### 1.1 Running a Pre-Trip SAFE & YPT Audit (`safe-audit`)
Deterministically validate Two-Deep Leadership, female-adult supervision rules when female youth attend, AHMR Part C triggers (>72 hours / resident camp / high adventure), Wilderness First Aid triggers (remote outings), and Safe Swim Defense / Safety Afloat requirements:

```bash
python ~/.nadia/skills/scouting/scouting-safety/scripts/safety_checklist.py safe-audit --activity "Weekend Canoe & Campout" --youth-count 14 --adult-count 3 --female-youth 4 --female-adults 1 --overnight --aquatics --hours-from-ems 1.5
```

### 1.2 Evaluating Heat Index & Wind Chill Risk (`weather-risk`)
Calculate exact NOAA/NWS Heat Index and Wind Chill values and output Scouting hazardous weather risk tiers with hydration, clothing, and shelter directives:

```bash
python ~/.nadia/skills/scouting/scouting-safety/scripts/safety_checklist.py weather-risk --temp-f 94 --humidity-pct 70 --wind-mph 5
python ~/.nadia/skills/scouting/scouting-safety/scripts/safety_checklist.py weather-risk --temp-f 18 --humidity-pct 45 --wind-mph 20
```

### 1.3 Auditing 12-Month AHMR Medical Form Expirations (`ahmr-check`)
Check single or batch Annual Health & Medical Record expiration dates against a planned trip date (supports single `--signed-date` or batch CSV/JSON via `--records`):

```bash
python ~/.nadia/skills/scouting/scouting-safety/scripts/safety_checklist.py ahmr-check --signed-date 2025-07-10 --trip-date 2026-08-15
python ~/.nadia/skills/scouting/scouting-safety/scripts/safety_checklist.py ahmr-check --records ./ahmr_roster.csv --trip-date 2026-07-20
```

---

## 2. Bundled Resources

- **`references/guide_to_safe_scouting.md`**: Quick-reference manual covering YPT / Safeguarding Youth barriers to abuse, the SAFE Checklist, Safe Swim Defense (8 points), Safety Afloat (9 points), Age-Appropriate Guidelines, Hazardous Weather & Lightning (30-30 rule), and AHMR Parts A/B/C rules.

---

## 3. Safety & Presentation Guidelines

1. **Zero Compromise on YPT**: Any `FAIL` on Two-Deep Leadership, female-adult supervision when female youth participate, or tenting/accommodations rules MUST be surfaced prominently as a **trip-blocking requirement** before departure.
2. **Medical Confidentiality**: Protect participant AHMR records and medical conditions; store only expiration status/compliance checklists in shared troop briefs (`storeBriefEntry`).
3. **Verify Official Updates**: Always treat the latest published *Scouting America Guide to Safe Scouting* (`scouting.org/health-and-safety/gss/`) as the authoritative governing policy.
