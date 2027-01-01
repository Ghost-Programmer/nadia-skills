---
name: scoutcraft-field-guide
description: Provides Scouting America scoutcraft instruction references (knots, lashings, Totin' Chip, Firem'n Chit, Leave No Trace, Wilderness First Aid), orienteering bearing and pace-count calculators, NOAA magnetic declination lookups, and EDGE-method clinic plans.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: scouting
  display-name: ScoutcraftFieldGuideSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory getNadiaProperty setNadiaProperty
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory, getNadiaProperty, setNadiaProperty]
properties: [nadia.prop.noaa.geomagApiKey]
---

# Scoutcraft Field Guide & Orienteering Skill

This skill equips `@Scoutmaster`, Troop Guides, Instructors, and Outdoor Ethics Guides with a comprehensive **Scouting America** scoutcraft field reference, precision orienteering math (haversine distance, true/magnetic bearings, back azimuth, pace-count conversion), live **NOAA NCEI World Magnetic Model (WMM)** declination lookups, and structured **EDGE-method** (**E**xplain, **D**emonstrate, **G**uide, **E**nable) troop instruction clinic plans.

---

## Setup Instructions

### Runtime & External API Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ and ensure `python` is on system `PATH`:
    - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
    - **macOS**: `brew install python`
    - **Linux**: `sudo apt install python3`
  - Uses Python's standard library only (zero `pip install` packages required).
- **NOAA Geomagnetism API Key (`nadia.prop.noaa.geomagApiKey`)** *(required only for `declination`)*:
  - Request a free NOAA NCEI Geomagnetic Calculator API key at [NOAA NCEI Geomagnetic Calculators](https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml).
  - Open **⚙️ System Settings ➔ Properties** in Nadia and set `nadia.prop.noaa.geomagApiKey=<your-noaa-key>` (or export `NOAA_GEOMAG_API_KEY`).
  - `bearing`, `pace-count`, and `clinic-plan` work completely offline without any API key.
- **Bundled Script**: `~/.nadia/skills/scouting/scoutcraft-field-guide/scripts/orienteering_calc.py`
- **Bundled Reference**: `~/.nadia/skills/scouting/scoutcraft-field-guide/references/scoutcraft_skills.md`

---

## 1. Core Operational Workflows

### 1.1 Computing Orienteering Distance, Magnetic Bearing & Back Azimuth (`bearing`)
Calculate haversine distance (miles, km, feet, meters), true bearing, magnetic bearing (East positive / West negative declination), and back azimuth between two GPS coordinates:

```bash
python ~/.nadia/skills/scouting/scoutcraft-field-guide/scripts/orienteering_calc.py bearing --lat1 37.8267 --lon1 -83.6285 --lat2 37.8412 --lon2 -83.6110 --declination -5.8
```

### 1.2 Fetching Live Magnetic Declination via NOAA NCEI (`declination`)
Look up exact magnetic declination (East/West degrees) for any latitude, longitude, and date using the NOAA World Magnetic Model API:

```bash
python ~/.nadia/skills/scouting/scoutcraft-field-guide/scripts/orienteering_calc.py declination --lat 37.8267 --lon -83.6285 --date 2026-06-15
```

### 1.3 Converting Orienteering Pace Counts (`pace-count`)
Calculate expected double-step paces for a First Class 1-mile orienteering course leg or convert measured paces back to feet and miles:

```bash
python ~/.nadia/skills/scouting/scoutcraft-field-guide/scripts/orienteering_calc.py pace-count --paces-per-100ft 20 --target-miles 1.0
python ~/.nadia/skills/scouting/scoutcraft-field-guide/scripts/orienteering_calc.py pace-count --paces-per-100ft 20 --measured-paces 264
```

### 1.4 Generating EDGE-Method Skill Clinic Plans (`clinic-plan`)
Generate a timed troop instruction station plan using the Scouting America **EDGE** method (`knots`, `lashings`, `compass`, `fire`, `first-aid`, `lnt`):

```bash
python ~/.nadia/skills/scouting/scoutcraft-field-guide/scripts/orienteering_calc.py clinic-plan --topic lashings --duration-min 30
```

---

## 2. Bundled Resources

- **`references/scoutcraft_skills.md`**: Complete field guide covering essential Scouts BSA knots, pioneering lashings, Totin' Chip & Firem'n Chit rules, Leave No Trace 7 Principles, Outdoor Code, map & compass navigation, and Wilderness First Aid triage (Hurry Cases, RICE, environmental injuries).

---

## 3. Safety & Teaching Guidelines

1. **Youth-Led EDGE Instruction**: Pair Star/Life/Eagle youth instructors with Scout–First Class candidates so senior scouts fulfill Life rank teaching requirements while younger scouts build mastery.
2. **Tool & Fire Supervision**: Enforce Totin' Chip blood-circle safety rules and Firem'n Chit water-bucket / cold-out rules at every practical outdoor clinic.
3. **Declination Convention**: Remember **"East is Least (subtract), West is Best (add)"** when converting True Map Bearings to Magnetic Compass Bearings. Persist local troop campout declination values in `saveMemory`.
