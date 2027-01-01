---
name: scouting-advancement
description: Parses Scoutbook and Internet Advancement CSV/PDF reports, audits Scouts BSA rank progression and Eagle Palm eligibility, and tracks time-gated advancement clocks (28-day fitness, 90-day chores, 13-week budgets, and rank tenure).
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: scouting
  display-name: ScoutingAdvancementSkill
allowed-tools: executeSessionCommand startProject stopProject storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, startProject, stopProject, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Scouting Advancement & Scoutbook Analytics Skill

This skill empowers `@Scoutmaster` and troop advancement coordinators to parse **Scouting America (Scouts BSA)** Scoutbook / Internet Advancement CSV and PDF exports, deterministically audit rank eligibility from Scout through Eagle and Eagle Palms, calculate exact days remaining before a youth's 18th birthday cutoff, and track all time-gated advancement clocks.

---

## Setup Instructions

### Runtime & Dependencies

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ and ensure `python` is on system `PATH`:
    - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
    - **macOS**: `brew install python`
    - **Linux**: `sudo apt install python3`
  - Uses Python's standard library only for CSV parsing, rank audits, and time-gated clock calculations (zero mandatory `pip install` packages).
- **Optional PDF Extraction (`pypdf`)**:
  - `parse-pdf` automatically uses `pypdf` if installed (`pip install pypdf`). If `pypdf` is absent, the script returns a clean JSON diagnostic message rather than crashing.
- **No API Keys Required**: Works completely offline (`properties: []`).
- **Bundled Script**: `~/.nadia/skills/scouting/scouting-advancement/scripts/scoutbook_parser.py`
- **Bundled Reference**: `~/.nadia/skills/scouting/scouting-advancement/references/rank_requirements.json`

---

## 1. Core Operational Workflows

### 1.1 Parsing Scoutbook / Internet Advancement CSV Exports (`parse-csv`)
Ingest a troop roster, advancement history, or merit badge CSV exported from Scoutbook / Internet Advancement into structured JSON:

```bash
python ~/.nadia/skills/scouting/scouting-advancement/scripts/scoutbook_parser.py parse-csv --file ./troop_advancement.csv
```

### 1.2 Parsing Individual or Troop Scoutbook PDF Reports (`parse-pdf`)
Extract rank status, BSA Member ID, earned and partial merit badges, and camping/hiking/service activity logs from a Scoutbook PDF report (uses `pypdf` when available):

```bash
python ~/.nadia/skills/scouting/scouting-advancement/scripts/scoutbook_parser.py parse-pdf --file ./scout_history.pdf
```

### 1.3 Deterministic Rank, Eagle Deadline & Palm Audit (`audit`)
Calculate next rank eligibility date, missing total and Eagle-required merit badges, service and conservation hour gaps, position-of-responsibility tenure, days until the 18th birthday cutoff, and Eagle Palm eligibility:

```bash
python ~/.nadia/skills/scouting/scouting-advancement/scripts/scoutbook_parser.py audit --rank "Star" --rank-date 2025-11-01 --mb-total 14 --mb-eagle 8 --service-hours 3 --por-months 4 --birth-date 2010-08-15
```

### 1.4 Time-Gated Requirement Clock Tracker (`clock-tracker`)
Compute exact milestone check-in dates and completion date for time-gated Scouts BSA requirements (`tenderfoot-fitness`, `personal-fitness`, `family-life-chores`, `personal-management-budget`, `star-tenure`, `life-tenure`, `eagle-tenure`):

```bash
python ~/.nadia/skills/scouting/scouting-advancement/scripts/scoutbook_parser.py clock-tracker --start-date 2026-01-15 --type personal-management-budget
```

---

## 2. Bundled Resources

- **`references/rank_requirements.json`**: Machine-readable Scouting America Scouts BSA rank definitions (Scout, Tenderfoot, Second Class, First Class, Star, Life, Eagle, and Eagle Palms), including tenure months, service hours, conservation rules, merit badge counts, eligible Positions of Responsibility, and time-gated requirement metadata.

---

## 3. Safety, Privacy & Presentation Guidelines

1. **Youth Privacy & Data Minimization**: Protect youth Personally Identifiable Information (PII) such as BSA Member IDs, dates of birth, and home addresses. Keep troop files inside the active project workspace (`startProject` -> work -> `stopProject`) and avoid exposing raw PII outside authorized troop reports.
2. **Official Advancement Verification**: Always remind leaders that official rank sign-offs, Scoutmaster Conferences, and Boards of Review are governed by the current *Scouting America Guide to Advancement* and recorded in Scoutbook Plus / Internet Advancement.
3. **Actionable Roadmaps**: Present audit findings as concise checklists (`[x]` / `[ ]`) with clear target dates, and log upcoming Scoutmaster Conferences or Boards of Review with `storeBriefEntry` and key milestones via `saveMemory`.
