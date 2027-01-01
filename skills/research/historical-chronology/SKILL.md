---
name: historical-chronology
description: Deterministic offline historical chronology utility for Julian/Gregorian calendar conversion with pre-1752 double-dating notes, tombstone/census birth-date calculation (exact & 8870 formula), US CPI historical inflation (1774-2026), English/British regnal year conversion (1066-present), and Chicago/Evidence Explained citations.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: research
  display-name: HistoricalChronologySkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Historical Chronology, Calendar & Citation Skill

This skill equips `@Historian`, `@Genealogist`, and `@Researcher` with a 100% deterministic, offline Python utility for verifying historical dates, reconciling Julian (Old Style) and Gregorian (New Style) records, computing birth dates from tombstone ages, translating historical US dollars into modern purchasing power (1774–2026), converting English/British regnal years (1066–present), and generating formatted **Chicago** and **Evidence Explained** source citations.

---

## Setup Instructions

### External App & Integration Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ and ensure `python` is on system `PATH`:
    - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
    - **macOS**: `brew install python`
    - **Linux**: `sudo apt install python3`
  - Uses Python's built-in standard library only (no `pip install` packages required).
- **100% Offline & Keyless**:
  - Requires no network access and no API keys (`properties: []`). All astronomical calendar algorithms, CPI tables, monarch reigns, and citation templates are bundled locally.
- **Bundled Script**: `~/.nadia/skills/research/historical-chronology/scripts/chronology_tool.py`.

---

## 1. Core Operational Workflows

### 1.1 Julian ↔ Gregorian Calendar Conversion (`calendar`)
Convert dates between Julian (Old Style) and Gregorian (New Style) using exact Julian Day Number arithmetic, including weekday calculation and automatic pre-1752 British/Colonial double-dating notes (Jan 1 – Mar 24 Lady Day New Year):

```bash
python ~/.nadia/skills/research/historical-chronology/scripts/chronology_tool.py calendar --date 1732-02-11 --from julian --to gregorian
```

### 1.2 Tombstone & Census Birth-Date Calculator (`age-calc`)
Compute an ancestor's birth date from a death/event date and stated age (`--years`, `--months`, `--days`) using both exact calendar subtraction and the classic genealogical **8870 formula**:

```bash
python ~/.nadia/skills/research/historical-chronology/scripts/chronology_tool.py age-calc --event-date 1884-07-14 --years 64 --months 3 --days 12
```

### 1.3 Historical US Dollar Purchasing Power (`inflation`)
Estimate historical purchasing power equivalents from **1774 through 2026** using the bundled Minneapolis Fed / BLS historical US CPI-U series:

```bash
python ~/.nadia/skills/research/historical-chronology/scripts/chronology_tool.py inflation --amount 150 --from-year 1865 --to-year 2026
```

### 1.4 Formatting Chicago & Evidence Explained Citations (`cite`)
Generate publication-ready first reference footnotes, short notes, and bibliography / source-list entries for `census`, `newspaper`, `archive`, and `book` sources:

```bash
python ~/.nadia/skills/research/historical-chronology/scripts/chronology_tool.py cite --style evidence-explained --type census --title "1880 U.S. census, Franklin County, Ohio, population schedule" --repository "FamilySearch" --date "12 April 2026" --details "Columbus Ward 4, p. 112B, dwelling 88, family 94" --url "https://www.familysearch.org/ark:/61903/1:1:example"
```

### 1.5 Converting English & British Regnal Dates (`regnal`)
Convert regnal year citations found in medieval charters, colonial land patents, and parliamentary statutes (e.g., *14 George III*, *32 Elizabeth I*) into exact calendar date ranges from William I (1066) through Charles III:

```bash
python ~/.nadia/skills/research/historical-chronology/scripts/chronology_tool.py regnal --monarch "George III" --regnal-year 14
```

---

## 2. Tool & Script Reference

| Subcommand / Tool | Required Arguments | Optional Arguments | Output / Purpose |
|---|---|---|---|
| `chronology_tool.py calendar` | `--date`, `--from`, `--to` | — | Exact Julian Day Number, converted date, day of week, calendar offset, and pre-1752 double-dating note. |
| `chronology_tool.py age-calc` | `--event-date` | `--years`, `--months`, `--days` | Exact calendar birth date, weekday, and classic genealogical 8870 formula comparison. |
| `chronology_tool.py inflation` | `--amount`, `--from-year` | `--to-year` (default `2026`) | Historical US CPI purchasing power equivalent, multiplier, and cumulative inflation percentage (1774–2026). |
| `chronology_tool.py cite` | `--type`, `--title` | `--style`, `--author`, `--repository`, `--date`, `--url`, `--details` | Formatted `firstReferenceNote`, `shortNote`, and `bibliography` in `chicago` or `evidence-explained` style. |
| `chronology_tool.py regnal` | `--monarch` | `--regnal-year` | Reign metadata or exact `startDate`–`endDate` span for English/British regnal years (1066–present). |
| `saveMemory` / `storeBriefEntry` | Content | Tags / metadata | Persist reconciled timelines, calculated birth dates, and standardized source citations. |

---

## 3. Historical Citation & Safety Guidelines

1. **Always Run the Script Instead of Mental Math**: Never estimate Julian/Gregorian offsets, regnal spans, or CPI multipliers mentally—always invoke `chronology_tool.py` for deterministic, reproducible calculations.
2. **Preserve Original Old Style Dates**: When transcribing pre-1752 English/Colonial or pre-1918 Russian/Eastern European records, quote the original date verbatim (including double-dating such as *11 February 1731/32 O.S.*) and place the converted New Style date in brackets.
3. **Contextualize Historical Inflation**: CPI measures consumer basket purchasing power and does not capture relative wage share, GDP share, or land/asset value; always state the CPI methodology when reporting historical dollar equivalents.
4. **Verify Tombstone Age Tolerance**: Treat calculated tombstone birth dates as approximate (±1–2 days or more if age was rounded) until corroborated by primary birth, baptismal, or civil registration records.
