---
name: national-archives
description: Searches the US National Archives and Records Administration (NARA) Catalog API v2 for archival descriptions, military and federal record groups, NAID metadata, and digitized citizen archivist transcriptions/OCR.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: research
  display-name: NationalArchivesSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory getNadiaProperty setNadiaProperty
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory, getNadiaProperty, setNadiaProperty]
properties: [nadia.prop.nara.apiKey]
---

# US National Archives Skill (`NARA Catalog API v2`)

This skill empowers `@Historian`, `@Genealogist`, and `@Researcher` to query the **[US National Archives (NARA) Catalog API v2](https://catalog.archives.gov/api/v2/)** for federal records, military pension and muster files, census schedules, diplomatic dispatches, digitized holdings, and citizen archivist transcriptions/OCR.

---

## Setup Instructions

### External App & Integration Setup

1. **Python 3.10+ Runtime**:
   - Install Python 3.10+ and ensure `python` is on system `PATH`:
     - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
     - **macOS**: `brew install python`
     - **Linux**: `sudo apt install python3`
   - Uses Python's built-in standard library only (no `pip install` packages required).
2. **NARA Catalog API v2 Key (`nadia.prop.nara.apiKey`)**:
   - Request a free NARA Catalog API v2 key via the [NARA Developer Portal](https://www.archives.gov/developer).
   - Open **⚙️ System Settings ➔ Properties** in Nadia and set `nadia.prop.nara.apiKey=<your-nara-api-key>` (or set the `NARA_API_KEY` environment variable as a fallback).
3. **Bundled Script**: `~/.nadia/skills/research/national-archives/scripts/nara_search.py`.

---

## 1. Core Operational Workflows

### 1.1 Searching NARA Archival Descriptions (`search`)
Search federal holdings by keyword, optional Record Group number (`--record-group`, e.g., `15` Veterans Administration, `29` Bureau of the Census, `94` Adjutant General's Office), description level (`--level`), and year bounds (`--start-year` / `--end-year`):

```bash
python ~/.nadia/skills/research/national-archives/scripts/nara_search.py search --query "Gettysburg casualty list" --record-group 94 --level fileUnit --start-year 1863 --end-year 1865 --limit 10
```

### 1.2 Fetching Complete Record Metadata by NAID (`record`)
Retrieve full archival provenance—including parent Record Group / Series hierarchy (`ancestors`), creators, scope and content notes, access restrictions, and digitized object URLs—for a specific National Archives Identifier (`--naid`):

```bash
python ~/.nadia/skills/research/national-archives/scripts/nara_search.py record --naid 595140
```

### 1.3 Searching Citizen Archivist Transcriptions & Digitized OCR (`transcriptions`)
Search online digitized NARA records and extract citizen-transcribed or OCR text snippets alongside direct image/PDF links:

```bash
python ~/.nadia/skills/research/national-archives/scripts/nara_search.py transcriptions --query "Revolutionary War pension application" --limit 10
```

---

## 2. Tool & Script Reference

| Subcommand / Tool | Required Arguments | Optional Arguments | Output / Purpose |
|---|---|---|---|
| `nara_search.py search` | `--query` | `--record-group`, `--level`, `--start-year`, `--end-year`, `--limit` | JSON list of matching NARA descriptions with `naId`, Record Group, dates, creators, and `catalogUrl`. |
| `nara_search.py record` | `--naid` | — | Full JSON metadata for a single NAID including ancestor hierarchy, restrictions, digital objects, and transcriptions. |
| `nara_search.py transcriptions` | `--query` | `--limit` | JSON list of online digitized records with extracted transcription/OCR snippets and digital object URLs. |
| `getNadiaProperty` / `setNadiaProperty` | Property key | Value | Inspect or store `nadia.prop.nara.apiKey` in Nadia's local property store. |
| `saveMemory` / `storeBriefEntry` | Content | Tags / metadata | Persist verified NAIDs, Record Group citations, and research leads. |

---

## 3. Historical Citation & Safety Guidelines

1. **Standard NARA Archival Citation**: Always cite NARA holdings with full provenance:
   - Item or File Unit Title and Creation Date
   - Series Title and Record Group Number (e.g., *Record Group 94: Records of the Adjutant General's Office*)
   - National Archives Identifier (`NAID`) and canonical URL (`https://catalog.archives.gov/id/<NAID>`)
   - Repository: *National Archives and Records Administration (NARA)*
2. **Verify Citizen Transcriptions Against Original Images**: Treat citizen archivist transcriptions and automated OCR as finding aids; always note when a transcription has not been independently verified against the primary digitized image.
3. **API Key Hygiene & Rate Limits**: Never print, log, or embed `nadia.prop.nara.apiKey` in responses, memory entries, or briefs. Respect NARA API rate limits by using targeted queries and reasonable `--limit` values.
4. **Persist Key Discoveries**: Store verified archival NAIDs and dossier entries in memory with `saveMemory` or `storeBriefEntry`.
