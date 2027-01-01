---
name: field-geology-companion
description: Deterministic field geology companion offering an offline ICS International Chronostratigraphic timescale lookup, structural geology calculator (right-hand rule, apparent dip, true thickness), NOAA WMM magnetic declination lookup, and standardized outcrop log generator.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: geo
  display-name: FieldGeologyCompanionSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory getNadiaProperty setNadiaProperty
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory, getNadiaProperty, setNadiaProperty]
properties: [nadia.prop.noaa.geomagApiKey]
---

# Field Geology Companion Skill (`ICS Timescale`, `Structural Math`, `NOAA WMM`, `Outcrop Logs`)

This skill equips the cognitive agent (`@Geologist`, `@Scoutmaster`, `@Researcher`) with deterministic field geology utilities: a complete offline **ICS International Chronostratigraphic Chart** (Hadean 4600 Ma to Holocene/Meghalayan), a **3D structural geology calculator** (right-hand rule dip direction, apparent dip along cross-sections, pole-to-plane, and true stratigraphic thickness), **NOAA NCEI World Magnetic Model (WMM) declination** lookups, and a standardized **Markdown field outcrop log card** generator.

---

## Setup Instructions

### External App & Integration Setup

1. **Python 3.10+ Runtime**:
   - Install Python 3.10+ on system `PATH` (uses standard library only; script at `~/.nadia/skills/geo/field-geology-companion/scripts/field_geology.py`).
2. **Offline Deterministic Capabilities (Keyless)**:
   - `timescale`, `structural`, and `outcrop-log` run 100% offline with zero external network or API key dependencies.
3. **NOAA NCEI Geomagnetic Calculator API Key (Optional — required only for live `declination` API calls)**:
   - Request a free NOAA NCEI Geomagnetic Calculator API key via [NOAA NCEI Magnetic Field Calculators](https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml).
   - Open **⚙️ System Settings ➔ Properties** in Nadia and set `nadia.prop.noaa.geomagApiKey=<your-noaa-key>` (or export `NOAA_GEOMAG_API_KEY`).
   - If the key is absent, `declination` gracefully returns compass correction guidance and the direct NOAA web calculator link.

---

## 1. Core Operational Workflows

### 1.1 Looking Up the Geologic Timescale (`timescale`)
Query the built-in ICS International Chronostratigraphic Chart by numeric age in millions of years ago (`--ma`) or by interval name (`--query`):

```bash
python ~/.nadia/skills/geo/field-geology-companion/scripts/field_geology.py timescale --ma 350
```

- **Look up an interval by name**:
  ```bash
  python ~/.nadia/skills/geo/field-geology-companion/scripts/field_geology.py timescale --query "Devonian"
  ```

### 1.2 Structural Geology Calculations (`structural`)
Compute right-hand rule dip direction, quadrant strike/dip, pole to plane, apparent dip along a cross-section azimuth, and true stratigraphic thickness across an inclined outcrop:

```bash
python ~/.nadia/skills/geo/field-geology-companion/scripts/field_geology.py structural --strike 45 --dip 35 --traverse-azimuth 110 --slope 5 --horizontal-dist 120
```

### 1.3 Computing Magnetic Declination for a Brunton Compass (`declination`)
Fetch World Magnetic Model (WMM) magnetic declination and annual secular variation for a field site and date:

```bash
python ~/.nadia/skills/geo/field-geology-companion/scripts/field_geology.py declination --lat 39.7392 --lon -104.9903 --date 2026-06-15
```

### 1.4 Generating a Standardized Field Outcrop Log Card (`outcrop-log`)
Produce a clean, archival Markdown outcrop card (ideal for saving via `storeBriefEntry` or `saveMemory`):

```bash
python ~/.nadia/skills/geo/field-geology-companion/scripts/field_geology.py outcrop-log --site "Red Rocks Hogback Station 4" --lat 39.6654 --lon -105.2057 --formation "Fountain Formation" --lithology "Coarse arkosic sandstone & conglomerate" --strike 345 --dip 38 --notes "Cross-bedded alluvial fan channel deposits; iron oxide cement."
```

---

## 2. Presentation Guidelines

1. For `timescale --ma`, present the full chronostratigraphic hierarchy (`Eon ➔ Era ➔ Period ➔ Epoch ➔ Age`) with exact Ma boundary spans and official ICS hex color codes.
2. For `structural`, clearly display inputs alongside computed **Right-Hand Rule Dip Direction**, **Quadrant Attitude**, **Apparent Dip**, **True Stratigraphic Thickness**, and **Vertical Drill Thickness**.
3. For `declination`, always remind the user of the Brunton compass rule (`East is Least / West is Best` when setting declination ring; `True Azimuth = Magnetic Azimuth + East Declination`).
4. For `outcrop-log`, render the generated Markdown card verbatim and offer to persist it to Nadia memory via `saveMemory`.
