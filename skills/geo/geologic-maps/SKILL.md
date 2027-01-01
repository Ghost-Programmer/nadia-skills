---
name: geologic-maps
description: Queries Macrostrat API v2 for surface bedrock geology, local stratigraphic columns, geologic unit definitions, and lithologies at any coordinate, and plots geologic formations on the Nadia World Map.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: geo
  display-name: GeologicMapsSkill
allowed-tools: showMap plotObject setFlag clearMap executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [showMap, plotObject, setFlag, clearMap, executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Geologic Maps & Stratigraphy Skill (`Macrostrat`)

This skill enables the cognitive agent (`@Researcher`, `@Scoutmaster`, `@Geologist`) to query the **[Macrostrat API v2](https://macrostrat.org/api/v2)** for surface bedrock geologic maps, local stratigraphic columns and rock units, stratigraphic lexicon definitions, and lithology references worldwide, and plot geologic map points on the interactive Nadia World Map.

---

## Setup Instructions

### External App & Integration Setup

1. **World Map Viewer PF4J Plugin (`world-map-viewer`)**:
   - In Nadia, open **⚙️ System Settings ➔ Plugins**.
   - Click **Install from URL...** and enter `https://github.com/Ghost-Programmer/nadia-plugins` (or click **Install from Disk...** to select `world-map-viewer-<version>.jar`, or place the JAR directly in `~/.nadia/plugins/`).
   - Verify `world-map-viewer` shows **STARTED / Enabled**, then open **View ➔ 🗺️ World Map** (or invoke `showMap()`).
2. **Python 3.10+ Runtime**:
   - Install Python 3.10+ on system `PATH` (uses standard library only; script at `~/.nadia/skills/geo/geologic-maps/scripts/macrostrat_query.py`).
3. **Macrostrat API v2 (Keyless)**:
   - Requires outbound HTTPS access to `https://macrostrat.org/api/v2`. No API keys are required (`properties: []`).

---

## 1. Core Operational Workflows

### 1.1 Identifying Surface Bedrock at a Coordinate (`point`)
Query the mapped surface bedrock formation, lithology, age interval, and geologic description at any latitude/longitude:

```bash
python ~/.nadia/skills/geo/geologic-maps/scripts/macrostrat_query.py point --lat 36.0544 --lon -112.1401
```

### 1.2 Retrieving a Local Stratigraphic Column (`column`)
Retrieve the regional Macrostrat stratigraphic column and stacked rock units (youngest to oldest) underlying a coordinate:

```bash
python ~/.nadia/skills/geo/geologic-maps/scripts/macrostrat_query.py column --lat 39.7392 --lon -104.9903 --limit 25
```

### 1.3 Searching the Stratigraphic Lexicon (`unit`)
Look up official formation, member, group, or supergroup definitions and age ranges by name:

```bash
python ~/.nadia/skills/geo/geologic-maps/scripts/macrostrat_query.py unit --name "Morrison" --limit 15
```

### 1.4 Looking Up Lithology Definitions (`lithology`)
Query Macrostrat's standardized lithology vocabulary (rock class, type, group, and color codes):

```bash
python ~/.nadia/skills/geo/geologic-maps/scripts/macrostrat_query.py lithology --name "limestone"
```

---

## 2. World Map Integration

When the user asks to inspect or map bedrock geology for one or more locations:
1. Call `showMap()` to open the World Map Viewer.
2. Run `macrostrat_query.py point` (and optionally `column`) for each target coordinate.
3. Call `setFlag(latitude, longitude, color)` to mark sampled geologic outcrops:
   - Cenozoic units (`< 66 Ma`): `"yellow"`
   - Mesozoic units (`66 - 252 Ma`): `"green"`
   - Paleozoic units (`252 - 539 Ma`): `"blue"`
   - Precambrian units (`> 539 Ma`): `"red"` or `"purple"`

---

## 3. Presentation Guidelines

1. Present `point` results with the **Unit / Formation Name**, **Geologic Interval & Age Range (Ma)**, **Primary Lithology**, and a concise **Description**.
2. Present `column` results in stratigraphic order (youngest at top, oldest at bottom) as a Markdown table with columns: `Unit / Formation`, `Age Interval`, `Age (Ma)`, `Thickness (m)`, `Lithology`, and `Environment`.
3. Include the source scale/reference when Macrostrat returns multiple map scales at a point (prefer higher-resolution local/regional maps over global overviews).
