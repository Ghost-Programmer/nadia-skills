---
name: historical-gazetteer
description: Resolves ancient, medieval, and historical place names to modern geographic coordinates using Pleiades, World Historical Gazetteer (WHG), and Wikidata, and plots historical sites on the Nadia World Map.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: research
  display-name: HistoricalGazetteerSkill
allowed-tools: showMap plotObject setFlag clearMap executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [showMap, plotObject, setFlag, clearMap, executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Historical Gazetteer & Ancient Places Skill (`Pleiades`, `WHG` & `Wikidata`)

This skill empowers `@Historian`, `@Genealogist`, and `@Cartographer` to resolve ancient, classical, medieval, and archaic place names (e.g., *Roma*, *Carthago*, *Constantinople*, *New Amsterdam*, *Königsberg*) into authoritative modern `(latitude, longitude)` coordinates via **[Pleiades](https://pleiades.stoa.org/)**, the **[World Historical Gazetteer (WHG)](https://whgazetteer.org/)**, and **[Wikidata](https://www.wikidata.org/)**, and visualize them directly on the **Nadia World Map**.

---

## Setup Instructions

### External App & Integration Setup

1. **World Map Viewer PF4J Plugin (`world-map-viewer`)**:
   - In Nadia, open **⚙️ System Settings ➔ Plugins**.
   - Verify `world-map-viewer` shows **STARTED / Enabled** (or install from `https://github.com/Ghost-Programmer/nadia-plugins`), then open **View ➔ 🗺️ World Map** (or invoke `showMap()`).
2. **Python 3.10+ Runtime**:
   - Install Python 3.10+ and ensure `python` is on system `PATH` (uses standard library only; no `pip install` required).
3. **Keyless Historical Gazetteer APIs**:
   - Requires outbound HTTPS access to `pleiades.stoa.org`, `whgazetteer.org`, and `www.wikidata.org`. Works out-of-the-box with zero API keys (`properties: []`).
4. **Bundled Script**: `~/.nadia/skills/research/historical-gazetteer/scripts/historical_gazetteer.py`.

---

## 1. Core Operational Workflows

### 1.1 Querying Ancient World Places via Pleiades (`pleiades`)
Look up an exact ancient place by its Pleiades numeric ID (e.g., `423025` for *Roma*, `433032` for *Pompeii*) or search by ancient/modern name (automatically falling back to WHG if RSS search yields no direct match):

```bash
python ~/.nadia/skills/research/historical-gazetteer/scripts/historical_gazetteer.py pleiades --place-id 423025
```

```bash
python ~/.nadia/skills/research/historical-gazetteer/scripts/historical_gazetteer.py pleiades --query "Pompeii" --limit 5
```

### 1.2 Searching the World Historical Gazetteer (`whg`)
Search historical toponyms, variant spellings, and attestations across time periods with optional 2-letter ISO country code (`--country`) and GeoNames feature class (`--fclasses`, e.g. `P` populated place, `A` administrative division):

```bash
python ~/.nadia/skills/research/historical-gazetteer/scripts/historical_gazetteer.py whg --name "Constantinople" --country "TR" --limit 10
```

### 1.3 Resolving Archaic Place Names to Modern Coordinates (`resolve`)
Resolve former city, empire, colony, or parish names (such as *New Amsterdam*, *Leningrad*, *Siam*, or *Danzig*) into modern WGS-84 `(latitude, longitude)` coordinates with historical inception/dissolution metadata for plotting on the Nadia World Map:

```bash
python ~/.nadia/skills/research/historical-gazetteer/scripts/historical_gazetteer.py resolve --name "New Amsterdam" --year 1650 --limit 5
```

---

## 2. World Map Integration

1. Call `showMap()` to bring up the Nadia World Map panel.
2. For each resolved historical location with valid `latitude` and `longitude`, call `setFlag(latitude, longitude, "blue")` (ancient/classical sites), `"green"` (settlements/migration stops), or `"orange"` (battlefields/disputed historical borders), or use `plotObject(...)` for richer annotations.
3. Call `clearMap()` before starting a new unrelated historical campaign or migration route visualization.

---

## 3. Tool & Script Reference

| Subcommand / Tool | Required Arguments | Optional Arguments | Output / Purpose |
|---|---|---|---|
| `historical_gazetteer.py pleiades` | `--place-id` or `--query` | `--limit` | Keyless JSON record(s) from Pleiades with attested ancient names, `placeTypes`, `latitude`, `longitude`, and `uri`. |
| `historical_gazetteer.py whg` | `--name` | `--country`, `--fclasses`, `--limit` | Keyless World Historical Gazetteer matches with variant names, timespans, country codes, and centroid `(latitude, longitude)`. |
| `historical_gazetteer.py resolve` | `--name` | `--year`, `--limit` | Keyless Wikidata-backed (with WHG fallback) modern coordinate resolution, aliases, inception/dissolved dates, and Wikipedia/Wikidata links. |
| `showMap` / `setFlag` / `plotObject` / `clearMap` | Coordinates / label | Color / metadata | Plot resolved historical places and migration routes on Nadia's World Map. |
| `saveMemory` / `storeBriefEntry` | Content | Tags / metadata | Persist verified historical place URIs and coordinates for multi-turn research. |

---

## 4. Historical Citation & Safety Guidelines

1. **Preserve Period Toponyms Alongside Modern Coordinates**: Always record the historical spelling as attested in the primary source (e.g., *Byzantium* / *Constantinople*) alongside the modern administrative name (*Istanbul, Turkey*) and authoritative gazetteer URI (Pleiades, WHG, or Wikidata QID).
2. **Coordinate Precision Awareness**: Ancient sites and historical polities often have approximate representative points (`reprPoint`) or polygon centroids rather than pinpoint street addresses—explicitly note uncertainty when plotting broad regions or unexcavated settlements.
3. **Avoid Modern Border Anachronisms**: Distinguish between the historical sovereignty of a place during `--year` and the modern ISO country code returned by gazetteer indices.
4. **Persist Key Discoveries**: Save resolved gazetteer URIs and coordinates in memory via `saveMemory`.
