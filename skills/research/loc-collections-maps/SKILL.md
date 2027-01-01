---
name: loc-collections-maps
description: Searches keyless Library of Congress digitized collections via the LOC JSON API, including Sanborn and Civil War maps, historical prints and photographs, manuscripts, curated collections, and full item bibliographic metadata.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: research
  display-name: LocCollectionsMapsSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Library of Congress Collections & Maps Skill (`LOC JSON API`)

This skill empowers `@Historian`, `@Genealogist`, and `@Researcher` to search keyless digitized primary sources from the **[Library of Congress (`loc.gov`)](https://www.loc.gov/apis/)**—including Sanborn Fire Insurance Maps, Civil War tactical maps, FSA/OWI Depression-era photographs, presidential and personal manuscripts, and specialized collections.

---

## Setup Instructions

### External App & Integration Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ and ensure `python` is on system `PATH`:
    - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
    - **macOS**: `brew install python`
    - **Linux**: `sudo apt install python3`
  - Uses Python's built-in standard library only (no `pip install` packages required).
- **Library of Congress JSON API (Keyless)**:
  - Requires outbound HTTPS access to `https://www.loc.gov`. Works out-of-the-box with no API keys (`properties: []`).
- **Bundled Script**: `~/.nadia/skills/research/loc-collections-maps/scripts/loc_collections.py`.

---

## 1. Core Operational Workflows

### 1.1 Searching Historical Maps (`maps`)
Search digitized Sanborn Fire Insurance Maps, panoramic bird's-eye city views, county landownership atlases, and Civil War battle maps by keyword, location, and date range (`YYYY/YYYY` or `YYYY`):

```bash
python ~/.nadia/skills/research/loc-collections-maps/scripts/loc_collections.py maps --query "Sanborn fire insurance" --location "Columbus Ohio" --dates "1885/1920" --limit 10
```

### 1.2 Searching Historical Prints & Photographs (`photos`)
Search the Prints & Photographs Division (including Brady Civil War negatives, FSA/OWI photography, and Historic American Buildings Survey images):

```bash
python ~/.nadia/skills/research/loc-collections-maps/scripts/loc_collections.py photos --query "migrant workers California" --dates "1935/1942" --limit 10
```

### 1.3 Searching Manuscripts & Personal Papers (`manuscripts`)
Search digitized letters, diaries, legislative drafts, and presidential paper collections:

```bash
python ~/.nadia/skills/research/loc-collections-maps/scripts/loc_collections.py manuscripts --query "Abraham Lincoln Gettysburg" --dates "1863/1865" --limit 10
```

### 1.4 Searching Named Curated Collections (`collection`)
Query a specific Library of Congress collection slug directly (such as `sanborn-maps`, `civil-war-maps`, `veterans-history-project-collection`, `george-washington-papers`, or `abraham-lincoln-papers`):

```bash
python ~/.nadia/skills/research/loc-collections-maps/scripts/loc_collections.py collection --slug "civil-war-maps" --query "Gettysburg" --limit 10
```

### 1.5 Inspecting Full Item Metadata & Media Links (`item`)
Retrieve complete bibliographic metadata, call numbers, repository notes, rights advisories, and downloadable image/PDF links for any LOC item permalink:

```bash
python ~/.nadia/skills/research/loc-collections-maps/scripts/loc_collections.py item --url "https://www.loc.gov/item/99447498/"
```

---

## 2. Tool & Script Reference

| Subcommand / Tool | Required Arguments | Optional Arguments | Output / Purpose |
|---|---|---|---|
| `loc_collections.py maps` | `--query` | `--location`, `--dates`, `--limit` | JSON list of digitized maps with title, date, location, thumbnail, and LOC permalink. |
| `loc_collections.py photos` | `--query` | `--dates`, `--limit` | JSON list of prints and photographs with contributor, date, subjects, and image URL. |
| `loc_collections.py manuscripts` | `--query` | `--dates`, `--limit` | JSON list of manuscripts, letters, and archival papers matching the query. |
| `loc_collections.py collection` | `--slug` | `--query`, `--limit` | JSON search scoped to a specific LOC collection (e.g., `sanborn-maps`, `civil-war-maps`). |
| `loc_collections.py item` | `--url` | — | Full JSON bibliographic record (`call_number`, `repository`, `rights`, `notes`, `resources`). |
| `saveMemory` / `storeBriefEntry` | Content | Tags / metadata | Persist verified LOC call numbers, map sheets, and primary-source permalinks. |

---

## 3. Historical Citation & Safety Guidelines

1. **Complete LOC Provenance**: Always record:
   - Creator / Cartographer / Photographer and Title
   - Publication or Creation Date and Collection Name (e.g., *Geography and Map Division, Library of Congress*)
   - Call Number / Control Number (retrieved via the `item` subcommand) and direct `https://www.loc.gov/item/...` permalink
2. **Rights & Reproduction Verification**: Always check the `rights` / `rights_advisory` field returned by `item` before assuming public-domain status, especially for post-1928 photographs or Veterans History Project oral histories.
3. **Polite Rate Limiting**: Keep `--limit` modest (5–20) and avoid rapid bulk scraping against `loc.gov` to prevent HTTP 429 rate-limit blocks.
4. **Persist Key Discoveries**: Store verified map sheets, photographs, and manuscript citations in memory using `saveMemory`.
