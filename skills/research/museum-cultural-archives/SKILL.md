---
name: museum-cultural-archives
description: Searches digitized artifacts, artworks, historical documents, and cultural heritage collections across the Metropolitan Museum of Art (keyless), Digital Public Library of America (DPLA API v2), and Smithsonian Open Access EDAN API.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: research
  display-name: MuseumCulturalArchivesSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory getNadiaProperty setNadiaProperty
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory, getNadiaProperty, setNadiaProperty]
properties: [nadia.prop.dpla.apiKey, nadia.prop.smithsonian.apiKey]
---

# Museum & Cultural Heritage Archives Skill (`Met Museum`, `DPLA` & `Smithsonian`)

This skill empowers `@Historian`, `@Curator`, and `@Researcher` to discover material culture, museum artifacts, fine art, and regional archival collections across three premier cultural heritage APIs:
- **[The Metropolitan Museum of Art Collection API](https://metmuseum.github.io/)** (**Keyless**, 470,000+ objects)
- **[Digital Public Library of America (DPLA) API v2](https://pro.dp.la/developers/api-codex)** (50M+ items from US state archives, libraries, and museums)
- **[Smithsonian Open Access EDAN API](https://edan.si.edu/openaccess/apidocs/)** (11M+ records across Smithsonian museums, including NMAH, NASM, NMNH, NPG, and NMAAHC)

---

## Setup Instructions

### External App & Integration Setup

1. **Python 3.10+ Runtime**:
   - Install Python 3.10+ and ensure `python` is on system `PATH` (uses standard library only; no `pip install` required).
2. **Metropolitan Museum of Art (`met`) — Keyless**:
   - Works out-of-the-box with zero configuration.
3. **DPLA API Key (`nadia.prop.dpla.apiKey`) — Optional (required for `dpla` subcommand)**:
   - Request a free API key following [DPLA Developer Policies](https://pro.dp.la/developers/policies#get-a-key).
   - In Nadia, open **⚙️ System Settings ➔ Properties** and set `nadia.prop.dpla.apiKey=<your-dpla-key>` (fallback env: `DPLA_API_KEY`).
4. **Smithsonian Open Access Key (`nadia.prop.smithsonian.apiKey`) — Optional (required for `smithsonian` subcommand)**:
   - Request a free `api.data.gov` key at [https://api.data.gov/signup/](https://api.data.gov/signup/).
   - In Nadia, open **⚙️ System Settings ➔ Properties** and set `nadia.prop.smithsonian.apiKey=<your-data-gov-key>` (fallback env: `SMITHSONIAN_API_KEY`).
5. **Bundled Script**: `~/.nadia/skills/research/museum-cultural-archives/scripts/museum_archives.py`.

---

## 1. Core Operational Workflows

### 1.1 Searching The Met Open Access Collection (`met` — Keyless)
Search artifacts and artworks by keyword, optional date bounds (`--date-begin` / `--date-end`, using negative integers for BCE), and digitized image availability (`--has-images`):

```bash
python ~/.nadia/skills/research/museum-cultural-archives/scripts/museum_archives.py met --query "Roman glass" --has-images --date-begin -100 --date-end 400 --limit 5
```

### 1.2 Searching State & Regional Collections via DPLA (`dpla`)
Search aggregated state historical societies, university special collections, and public libraries with optional state and date filters:

```bash
python ~/.nadia/skills/research/museum-cultural-archives/scripts/museum_archives.py dpla --query "Underground Railroad" --state "Ohio" --after "1830" --before "1865" --limit 10
```

### 1.3 Searching Smithsonian Open Access Holdings (`smithsonian`)
Search Smithsonian museums with optional `--unit-code` filtering (e.g., `NMAH` American History, `NASM` Air and Space, `NMNH` Natural History, `NPG` Portrait Gallery, `SAAM` American Art, `NMAAHC` African American History and Culture):

```bash
python ~/.nadia/skills/research/museum-cultural-archives/scripts/museum_archives.py smithsonian --query "Apollo 11" --unit-code "NASM" --limit 10
```

---

## 2. Tool & Script Reference

| Subcommand / Tool | Required Arguments | Optional Arguments | Auth / Output |
|---|---|---|---|
| `museum_archives.py met` | `--query` | `--has-images`, `--date-begin`, `--date-end`, `--limit` | **Keyless**. Returns Met object metadata (`objectID`, artist, culture, period, medium, `isPublicDomain`, `objectURL`). |
| `museum_archives.py dpla` | `--query` | `--state`, `--after`, `--before`, `--limit` | Requires `nadia.prop.dpla.apiKey`. Returns DPLA items with contributing institution (`dataProvider`), dates, and `isShownAt` URL. |
| `museum_archives.py smithsonian` | `--query` | `--unit-code`, `--limit` | Requires `nadia.prop.smithsonian.apiKey`. Returns Smithsonian EDAN rows with museum unit, places, notes, and media/record links. |
| `getNadiaProperty` / `setNadiaProperty` | Property key | Value | Inspect or store `nadia.prop.dpla.apiKey` and `nadia.prop.smithsonian.apiKey`. |
| `saveMemory` / `storeBriefEntry` | Content | Tags / metadata | Persist verified museum accession numbers, artifact metadata, and collection links. |

---

## 3. Historical Citation & Safety Guidelines

1. **Museum Object Citations**: When citing an artifact or archival item, always include:
   - Object Title, Creator / Culture, and Creation Date or Period
   - Medium / Dimensions (when relevant) and Object/Accession ID
   - Holding Institution (e.g., *The Metropolitan Museum of Art*, *National Museum of American History*, or DPLA's `dataProvider`) and permalink URL
2. **Distinguish Open Access (CC0) vs. Restricted Rights**: Check `isPublicDomain` (Met) or `rights` (DPLA) before claiming unrestricted reuse rights; DPLA aggregates materials under many distinct institutional licenses.
3. **API Key Hygiene**: Never expose `nadia.prop.dpla.apiKey` or `nadia.prop.smithsonian.apiKey` in chat output, logs, or saved memories.
4. **Sequential Request Etiquette**: For `met`, keep `--limit` concise (5–10) because each returned object ID triggers an individual `/objects/{id}` lookup.
