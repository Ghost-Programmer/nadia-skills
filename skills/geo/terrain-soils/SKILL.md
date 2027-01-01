---
name: terrain-soils
description: Queries USGS 3DEP Elevation Point Query Service (EPQS) for point elevations and terrain slope profiles, and USDA NRCS Soil Data Access (SSURGO) for soil series, drainage, hydrologic group, and taxonomy, with World Map plotting.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: geo
  display-name: TerrainSoilsSkill
allowed-tools: showMap plotObject setFlag clearMap executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [showMap, plotObject, setFlag, clearMap, executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Terrain Elevation & Soils Skill (`USGS EPQS` & `USDA NRCS SDA`)

This skill enables the cognitive agent (`@Geologist`, `@Scoutmaster`, `@Researcher`) to query high-resolution US elevation data via the **[USGS 3DEP Elevation Point Query Service (EPQS)](https://epqs.nationalmap.gov/v1/docs)**, compute multi-point topographic transects (elevation gain/loss, average grade %, max slope), and retrieve authoritative US soil map units and component series from the **[USDA NRCS Soil Data Access (SSURGO)](https://sdmdataaccess.sc.egov.usda.gov/)** API, with plotting on the Nadia World Map.

---

## Setup Instructions

### External App & Integration Setup

1. **World Map Viewer PF4J Plugin (`world-map-viewer`)**:
   - In Nadia, open **⚙️ System Settings ➔ Plugins**.
   - Click **Install from URL...** and enter `https://github.com/Ghost-Programmer/nadia-plugins` (or click **Install from Disk...** to select `world-map-viewer-<version>.jar`, or place the JAR directly in `~/.nadia/plugins/`).
   - Verify `world-map-viewer` shows **STARTED / Enabled**, then open **View ➔ 🗺️ World Map** (or invoke `showMap()`).
2. **Python 3.10+ Runtime**:
   - Install Python 3.10+ on system `PATH` (uses standard library only; script at `~/.nadia/skills/geo/terrain-soils/scripts/terrain_soil.py`).
3. **USGS EPQS & USDA NRCS SDA (Keyless)**:
   - Requires outbound HTTPS access to `https://epqs.nationalmap.gov` and `https://SDMDataAccess.sc.egov.usda.gov`. No API keys are required (`properties: []`).
   - *Coverage Note*: Both USGS 3DEP EPQS and USDA NRCS SSURGO cover the United States and US territories.

---

## 1. Core Operational Workflows

### 1.1 Querying Point Elevation (`elevation`)
Fetch exact USGS 3DEP ground elevation in `Meters` or `Feet` for any US coordinate:

```bash
python ~/.nadia/skills/geo/terrain-soils/scripts/terrain_soil.py elevation --lat 39.1178 --lon -106.4454 --units Feet
```

### 1.2 Computing a Terrain Elevation Profile (`profile`)
Sample USGS EPQS along a transect between two points to calculate total horizontal distance, cumulative elevation gain/loss, average grade %, and steepest segment slope:

```bash
python ~/.nadia/skills/geo/terrain-soils/scripts/terrain_soil.py profile --lat1 37.7459 --lon1 -119.5332 --lat2 37.7485 --lon2 -119.5470 --samples 10 --units Meters
```

### 1.3 Querying USDA NRCS Soil Series & Properties (`soil`)
Query SSURGO map units and soil components at a coordinate to inspect soil series name, drainage class, hydrologic soil group (`A`–`D`), representative slope, farmland classification, and USDA soil taxonomy:

```bash
python ~/.nadia/skills/geo/terrain-soils/scripts/terrain_soil.py soil --lat 41.8781 --lon -93.0977
```

---

## 2. World Map Integration

When the user asks to map an elevation transect or soil sampling site:
1. Call `showMap()` to ensure the World Map Viewer is active.
2. For an elevation `profile`, plot the start (`"green"`), highest/steepest point (`"red"`), and end (`"blue"`) via `setFlag(latitude, longitude, color)`.
3. For `soil` sites, plot the sampled location using `"green"` (well-drained / Group A–B) or `"orange"` (poorly drained / Group C–D / steep slope).

---

## 3. Presentation Guidelines

1. Report point elevations in **both meters and feet** so geologists and backcountry hikers can read them immediately.
2. For `profile`, present a summary block (Distance, Elevation Gain/Loss, Net Change, Average Grade %, Max Slope % / Degrees) followed by a compact Markdown table of sampled transect stations.
3. For `soil`, present a Markdown table of component series sorted by component percentage (`comppct_r`), showing `Soil Series`, `% of Map Unit`, `Drainage Class`, `Hydrologic Group`, `Slope (%)`, and `USDA Taxonomy`.
