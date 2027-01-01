---
name: fossils-paleobiology
description: Queries the Paleobiology Database (PBDB) API v1.2 for fossil occurrences, taxonomic profiles, fossiliferous strata, and geologic time intervals, and plots fossil localities on the Nadia World Map.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: geo
  display-name: FossilsPaleobiologySkill
allowed-tools: showMap plotObject setFlag clearMap executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [showMap, plotObject, setFlag, clearMap, executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Fossils & Paleobiology Skill (`PBDB`)

This skill empowers the cognitive agent (`@Researcher`, `@Scoutmaster`, `@Geologist`) to query the **[Paleobiology Database (PBDB) API v1.2](https://paleobiodb.org/data1.2/)** for documented fossil occurrences, taxonomic classifications and paleoecology, fossiliferous formations/strata, and official geologic time intervals, and plot fossil localities directly onto the interactive Nadia World Map.

---

## Setup Instructions

### External App & Integration Setup

1. **World Map Viewer PF4J Plugin (`world-map-viewer`)**:
   - In Nadia, open **⚙️ System Settings ➔ Plugins**.
   - Click **Install from URL...** and enter `https://github.com/Ghost-Programmer/nadia-plugins` (or click **Install from Disk...** to select `world-map-viewer-<version>.jar`, or place the JAR directly in `~/.nadia/plugins/`).
   - Verify `world-map-viewer` shows **STARTED / Enabled**, then open **View ➔ 🗺️ World Map** (or invoke `showMap()`).
2. **Python 3.10+ Runtime**:
   - Install Python 3.10+ on system `PATH` (uses standard library only; script at `~/.nadia/skills/geo/fossils-paleobiology/scripts/pbdb_query.py`).
3. **Paleobiology Database API v1.2 (Keyless)**:
   - Requires outbound HTTPS access to `https://paleobiodb.org/data1.2/`. No API keys are required (`properties: []`).

---

## 1. Core Operational Workflows

### 1.1 Searching Fossil Occurrences (`occurrences`)
Search documented fossil specimens by taxon, geologic interval, state/country, or coordinate bounding box:

```bash
python ~/.nadia/skills/geo/fossils-paleobiology/scripts/pbdb_query.py occurrences --taxon "Tyrannosauridae" --interval "Cretaceous" --country "US" --limit 20
```

- **Search around field coordinates**:
  ```bash
  python ~/.nadia/skills/geo/fossils-paleobiology/scripts/pbdb_query.py occurrences --lat 40.4406 --lon -109.3032 --radius-deg 0.5 --limit 20
  ```

### 1.2 Looking Up a Fossil Taxon Profile (`taxon`)
Retrieve taxonomic hierarchy, stratigraphic range, occurrence counts, and paleoecology (environment, motility, diet, life habit):

```bash
python ~/.nadia/skills/geo/fossils-paleobiology/scripts/pbdb_query.py taxon --name "Trilobita"
```

### 1.3 Querying Fossiliferous Formations & Strata (`strata`)
Look up geologic formations, groups, and members recorded in PBDB by name or US state:

```bash
python ~/.nadia/skills/geo/fossils-paleobiology/scripts/pbdb_query.py strata --name "Morrison" --state "UT" --limit 15
```

### 1.4 Querying Geologic Time Intervals (`intervals`)
Fetch official PBDB geologic time scales and interval age boundaries (default scale `1` = International Chronostratigraphic Chart):

```bash
python ~/.nadia/skills/geo/fossils-paleobiology/scripts/pbdb_query.py intervals --scale 1 --name "Jurassic"
```

---

## 2. World Map Integration

When the user asks to map fossil localities:
1. Call `showMap()` to open the World Map Viewer.
2. Run `pbdb_query.py occurrences` with the requested taxon, interval, or geographic filters.
3. For each occurrence with valid coordinates, call `setFlag(latitude, longitude, color)`:
   - Cenozoic fossils (`< 66 Ma`): `"yellow"`
   - Mesozoic fossils (`66 - 252 Ma`): `"green"`
   - Paleozoic fossils (`252 - 539 Ma`): `"blue"`
   - Precambrian / Ediacaran (`> 539 Ma`): `"purple"`

---

## 3. Presentation Guidelines

1. Present fossil occurrences in a Markdown table with columns: `Taxon`, `Formation / Stratum`, `Geologic Interval`, `Age (Ma)`, `Location (State/Country)`, and `Coordinates (Lat, Lon)`.
2. For `taxon` profiles, summarize taxonomy (`Phylum ➔ Class ➔ Order ➔ Family`), temporal span (`first appearance - last appearance Ma`), and paleoecology (habitat, diet, motility).
3. Remind field explorers to verify land-management regulations (BLM, NPS, state, and private land fossil collecting permits) before collecting specimens.
