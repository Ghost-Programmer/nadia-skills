---
name: medication-cabinet
description: Manages a local personal medication cabinet JSON registry, tracks overdue and upcoming prescription refills, monitors active FDA Class I/II/III drug recalls via openFDA, and exports printable Markdown Doctor Visit Medication Lists.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: medical
  display-name: MedicationCabinetSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Personal Medication Cabinet & Recall Monitor Skill (`Local Registry` + `openFDA Recalls`)

This skill empowers Nadia agents to maintain a structured personal medication list in local storage (`~/.nadia/session/brain/medication_cabinet.json` by default), flag overdue or upcoming prescription refills, check all recorded medications against active **FDA Enforcement Recalls (Class I, II, and III)** via openFDA, and export clean, printable **Doctor Visit Medication Lists** in Markdown.

---

## Medical Safety & Non-Diagnostic Guardrail

> **Personal Organization & Reference Tool Only — Not Medical Advice:** This skill helps organize user-supplied medication schedules, refill dates, and public FDA recall notices strictly for personal record-keeping and appointment preparation. It does **not** constitute medical advice, diagnosis, prescribing, or clinical monitoring. **Never advise a user to abruptly stop taking a prescribed medication based on a recall notice alone** — always instruct them to verify the exact manufacturer and lot number on their bottle with their pharmacist or prescribing physician immediately.

---

## Setup Instructions

### External App & Integration Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ on system `PATH` (uses Python standard library only; no `pip install` packages required).
- **Local Cabinet Storage**:
  - Stored by default at `~/.nadia/session/brain/medication_cabinet.json` (override per command with `--file <path>`). Parent directories are created automatically.
- **FDA Recall Checking (Keyless)**:
  - The `check-recalls` subcommand queries `https://api.fda.gov/drug/enforcement.json` keyless out-of-the-box (`properties: []`; if `nadia.prop.openfda.apiKey` or `FDA_API_KEY` is already configured, it is used automatically for higher rate limits).
- **Bundled Script**: `~/.nadia/skills/medical/medication-cabinet/scripts/med_cabinet.py`.

---

## 1. Core Operational Workflows

### 1.1 Adding or Updating a Medication (`add`)
Add a new medication (or update an existing medication by name) with dose, frequency, prescriber, Rx number, refill date (`YYYY-MM-DD`), and notes:

```bash
python ~/.nadia/skills/medical/medication-cabinet/scripts/med_cabinet.py add --name "Lisinopril" --dose "10 mg" --frequency "Once daily in morning" --prescriber "Dr. Patel" --rx-number "RX-482910" --refill-date "2026-06-15" --notes "Check blood pressure weekly"
```

### 1.2 Listing & Removing Medications (`list`, `remove`)
View all medications currently stored in the cabinet or remove a discontinued medication:

```bash
python ~/.nadia/skills/medical/medication-cabinet/scripts/med_cabinet.py list
python ~/.nadia/skills/medical/medication-cabinet/scripts/med_cabinet.py remove --name "Lisinopril"
```

### 1.3 Tracking Overdue & Upcoming Refills (`refills`)
Check which medications are overdue or due for refill within a configurable lookahead window (`--days-ahead`, default `14`):

```bash
python ~/.nadia/skills/medical/medication-cabinet/scripts/med_cabinet.py refills --days-ahead 14
```

### 1.4 Checking Active FDA Recalls (`check-recalls`)
Scan every medication in the user's cabinet against ongoing FDA Drug Enforcement Reports (Class I, II, and III recalls):

```bash
python ~/.nadia/skills/medical/medication-cabinet/scripts/med_cabinet.py check-recalls
```

### 1.5 Exporting a Printable Doctor Visit Medication List (`export-visit`)
Generate a clean Markdown Doctor Visit Medication List (returned in JSON or raw Markdown with `--format markdown`, and optionally saved to disk with `--output`):

```bash
python ~/.nadia/skills/medical/medication-cabinet/scripts/med_cabinet.py export-visit --patient-name "Alex Rivera" --allergies "Penicillin, Sulfa" --output ~/.nadia/session/brain/doctor_visit_meds.md
```

---

## 2. Presentation Guidelines

1. **Clear Status Badges for Refills & Recalls**: Highlight **OVERDUE** refills and **Class I** (highest risk) recalls prominently at the top of responses, clearly stating the recalling firm, recall number, initiation date, and reason for recall.
2. **Privacy & Data Hygiene**: Keep personal health details confined to the local cabinet file and Nadia session tools (`storeBriefEntry`, `saveMemory` / `searchMemory` only when the user wants preferences or allergies remembered across sessions).
3. **Cross-Skill Safety Checks**: After adding a new medication to the cabinet, proactively offer to run `drug-interactions` (`check`) across the cabinet list or look up a `patient-drug-guide` monograph.
