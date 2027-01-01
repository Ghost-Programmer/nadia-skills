---
name: volcano-hazards
description: Monitors active US volcanoes, alert levels, aviation color codes, and Volcanic Activity Notices via the USGS Volcano Hazards Program (HANS) API and plots volcanic hazards on the Nadia World Map.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: geo
  display-name: VolcanoHazardsSkill
allowed-tools: showMap plotObject setFlag clearMap executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [showMap, plotObject, setFlag, clearMap, executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Volcano Hazards & Activity Skill (`USGS HANS`)

This skill enables the cognitive agent (`@Scoutmaster`, `@Researcher`, `@Geologist`) to monitor active US volcanoes, volcano alert levels (`NORMAL`, `ADVISORY`, `WATCH`, `WARNING`), aviation color codes (`GREEN`, `YELLOW`, `ORANGE`, `RED`), and recent Volcanic Activity Notices from the **[USGS Volcano Hazards Program HANS API](https://volcanoes.usgs.gov/hans-public/api/)**, and plot active or monitored volcanoes directly on the interactive Nadia World Map.

---

## Setup Instructions

### External App & Integration Setup

1. **World Map Viewer PF4J Plugin (`world-map-viewer`)**:
   - In Nadia, open **⚙️ System Settings ➔ Plugins**.
   - Click **Install from URL...** and enter `https://github.com/Ghost-Programmer/nadia-plugins` (or click **Install from Disk...** to select `world-map-viewer-<version>.jar`, or place the JAR directly in `~/.nadia/plugins/`).
   - Verify `world-map-viewer` shows **STARTED / Enabled**, then open **View ➔ 🗺️ World Map** (or invoke `showMap()`).
2. **Python 3.10+ Runtime**:
   - Install Python 3.10+ on system `PATH` (uses standard library only; script at `~/.nadia/skills/geo/volcano-hazards/scripts/volcano_monitor.py`).
3. **USGS Volcano HANS API (Keyless)**:
   - Requires outbound HTTPS access to `https://volcanoes.usgs.gov/hans-public/api/`. No API keys are required (`properties: []`).

---

## 1. Core Operational Workflows

### 1.1 Checking Elevated Volcanoes (`elevated`)
Retrieve all US volcanoes currently at elevated alert levels (`ADVISORY`, `WATCH`, `WARNING`) or aviation color codes (`YELLOW`, `ORANGE`, `RED`):

```bash
python ~/.nadia/skills/geo/volcano-hazards/scripts/volcano_monitor.py elevated --limit 50
```

### 1.2 Listing Monitored or All US Volcanoes (`list`)
List US volcanoes, optionally filtered to actively monitored volcanoes or by region/observatory (e.g., `Alaska`, `Hawaii`, `Cascades`, `California`, `Yellowstone`):

```bash
python ~/.nadia/skills/geo/volcano-hazards/scripts/volcano_monitor.py list --monitored-only --region "Cascades" --limit 25
```

### 1.3 Inspecting a Specific Volcano (`detail`)
Fetch detailed status, coordinates, elevation, observatory, and threat level by volcano name, code, or Smithsonian VNUM (e.g., `"Kilauea"`, `"Mount St. Helens"`, `332010`):

```bash
python ~/.nadia/skills/geo/volcano-hazards/scripts/volcano_monitor.py detail --volcano "Kilauea"
```

### 1.4 Fetching Recent Volcanic Activity Notices (`notices`)
Retrieve recent USGS volcano notices/bulletins (VAN, VONA, Weekly Updates) for the past N days or for a specific volcano:

```bash
python ~/.nadia/skills/geo/volcano-hazards/scripts/volcano_monitor.py notices --days 14 --limit 15
```

- **Filter by volcano**:
  ```bash
  python ~/.nadia/skills/geo/volcano-hazards/scripts/volcano_monitor.py notices --days 30 --volcano "Kilauea" --limit 10
  ```

---

## 2. World Map Integration

When the user asks to map active or elevated volcanoes:
1. Call `showMap()` to ensure the World Map Viewer is visible.
2. Run `volcano_monitor.py elevated` (or `list`) to obtain volcano coordinates and status levels.
3. For each volcano, call `setFlag(latitude, longitude, color)` mapped to the aviation color code / alert level:
   - `RED` / `WARNING`: `"red"`
   - `ORANGE` / `WATCH`: `"orange"`
   - `YELLOW` / `ADVISORY`: `"yellow"`
   - `GREEN` / `NORMAL`: `"green"`

---

## 3. Presentation Guidelines

1. Present elevated volcanoes in a Markdown table with columns: `Volcano`, `Region / Observatory`, `Alert Level`, `Aviation Color`, `Coordinates (Lat, Lon)`, and `Last Updated / Notice`.
2. Explicitly highlight any volcano at `WATCH`/`WARNING` or `ORANGE`/`RED` aviation color code at the top of the briefing.
3. When plotting on the World Map, confirm how many volcanoes were plotted and summarize their status distribution.
