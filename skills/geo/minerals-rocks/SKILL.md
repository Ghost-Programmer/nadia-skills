---
name: minerals-rocks
description: Identifies minerals offline by physical properties (Mohs hardness, streak, luster, cleavage, specific gravity), queries Mindat geomaterials, and locates historic mines and mineral deposits via USGS MRDS with World Map plotting.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: geo
  display-name: MineralsRocksSkill
allowed-tools: showMap plotObject setFlag clearMap executeSessionCommand storeBriefEntry searchMemory saveMemory getNadiaProperty setNadiaProperty
tools: [showMap, plotObject, setFlag, clearMap, executeSessionCommand, storeBriefEntry, searchMemory, saveMemory, getNadiaProperty, setNadiaProperty]
properties: [nadia.prop.mindat.apiKey]
---

# Minerals, Rocks & Deposits Skill (`Offline Key`, `Mindat`, `USGS MRDS`)

This skill equips the cognitive agent (`@Geologist`, `@Scoutmaster`, `@Researcher`) with an offline diagnostic mineral identification engine (65+ common rock-forming, ore, carbonate, evaporite, and metamorphic index minerals), live **[Mindat.org API v1](https://api.mindat.org/v1/)** geomaterial lookups, and **[USGS Mineral Resources Data System (MRDS)](https://mrdata.usgs.gov/mrds/)** historic mine and mineral deposit searches, with interactive plotting on the Nadia World Map.

A dichotomous field guide for igneous, sedimentary, and metamorphic rocks plus the Mohs hardness scale is bundled at `references/rock_mineral_id_key.md`.

---

## Setup Instructions

### External App & Integration Setup

1. **World Map Viewer PF4J Plugin (`world-map-viewer`)**:
   - In Nadia, open **⚙️ System Settings ➔ Plugins**.
   - Click **Install from URL...** and enter `https://github.com/Ghost-Programmer/nadia-plugins` (or click **Install from Disk...** to select `world-map-viewer-<version>.jar`, or place the JAR directly in `~/.nadia/plugins/`).
   - Verify `world-map-viewer` shows **STARTED / Enabled**, then open **View ➔ 🗺️ World Map** (or invoke `showMap()`).
2. **Python 3.10+ Runtime**:
   - Install Python 3.10+ on system `PATH` (uses standard library only; script at `~/.nadia/skills/geo/minerals-rocks/scripts/mineral_lookup.py`).
3. **Mindat.org API Key (Optional — required only for `mindat` subcommand)**:
   - Register at [Mindat.org](https://www.mindat.org/) and request a Mindat API token from your account settings.
   - Open **⚙️ System Settings ➔ Properties** in Nadia and set `nadia.prop.mindat.apiKey=<your-mindat-token>` (or export `MINDAT_API_KEY`).
   - Both `identify` (100% offline) and `localities` (USGS MRDS) operate keyless out-of-the-box.

---

## 1. Core Operational Workflows

### 1.1 Identifying a Mineral Offline by Physical Properties (`identify`)
Filter the built-in mineral reference dataset by Mohs hardness range, streak, luster, color, or partial name:

```bash
python ~/.nadia/skills/geo/minerals-rocks/scripts/mineral_lookup.py identify --hardness-min 5.5 --hardness-max 7.0 --luster metallic --streak black
```

- **Look up a specific mineral by name**:
  ```bash
  python ~/.nadia/skills/geo/minerals-rocks/scripts/mineral_lookup.py identify --name "fluorite"
  ```

### 1.2 Querying Mindat.org Geomaterials (`mindat`)
Fetch authoritative IMA mineral formulas, crystal system, optical/physical metadata, and Mindat IDs (requires `nadia.prop.mindat.apiKey`):

```bash
python ~/.nadia/skills/geo/minerals-rocks/scripts/mineral_lookup.py mindat --name "Azurite" --limit 10
```

### 1.3 Searching USGS MRDS Mineral Localities & Historic Mines (`localities`)
Query USGS MRDS for mines, prospects, and mineral deposits by US state and commodity (e.g., `gold`, `copper`, `fluorite`, `silver`, `quartz`, `uranium`):

```bash
python ~/.nadia/skills/geo/minerals-rocks/scripts/mineral_lookup.py localities --state "CO" --commodity "gold" --limit 15
```

### 1.4 Field Rock Identification Reference (`references/rock_mineral_id_key.md`)
Read `~/.nadia/skills/geo/minerals-rocks/references/rock_mineral_id_key.md` whenever guiding a user through igneous, sedimentary, or metamorphic hand-sample identification or Mohs scratch testing.

---

## 2. World Map Integration

When the user asks to map mineral deposits or historic mines:
1. Call `showMap()` to open the World Map Viewer.
2. Run `mineral_lookup.py localities` to retrieve site coordinates, deposit names, and commodities.
3. For each locality with valid latitude/longitude, call `setFlag(latitude, longitude, color)`:
   - Precious / metallic ores (Au, Ag, Cu, Pb, Zn, Fe): `"orange"` or `"yellow"`
   - Industrial / non-metallic minerals (fluorite, barite, quartz, gypsum): `"blue"`
   - Active producers vs. historic prospects: `"green"` for active/past producers, `"purple"` for prospects/occurrences.

---

## 3. Presentation Guidelines

1. Present `identify` matches in a Markdown table with columns: `Mineral`, `Formula`, `Mohs Hardness`, `Streak`, `Luster`, `Cleavage / Fracture`, `SG`, and `Diagnostic Tests`.
2. When multiple candidate minerals match a user's field observation, suggest the single most decisive next test (e.g., dilute 10% HCl effervescence, steel nail scratch at Mohs 6.5, unglazed porcelain streak plate, or magnet test) to distinguish them.
3. Remind users never to enter abandoned mine workings (`Stay Out — Stay Alive`) and to respect private claims and public-land collecting rules.
