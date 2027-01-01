---
name: dailymed-labels
description: Queries the NLM DailyMed REST API v2 to search official FDA Structured Product Labeling (SPL) documents, parse clinical prescribing sections from HL7 SPL XML (boxed warnings, indications, dosage, contraindications, adverse reactions, drug interactions, pregnancy/lactation), and retrieve official pill/package image URLs.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: medical
  display-name: DailymedLabelsSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# DailyMed Official FDA Drug Labels Skill (`NLM DailyMed v2`)

This skill empowers Nadia agents to search and parse official FDA Structured Product Labeling (**SPL**) package inserts from the **[NLM DailyMed REST API v2](https://dailymed.nlm.nih.gov/dailymed/app-support-web-services.cfm)**, extracting clean plain-text clinical sections directly from HL7 SPL XML documents along with official pill and packaging media URLs.

---

## Medical Safety & Non-Diagnostic Guardrail

> **Informational Reference Only — Not Medical Advice:** Official FDA prescribing information retrieved from NLM DailyMed is provided strictly for educational and reference purposes. It does **not** constitute medical advice, clinical diagnosis, or prescribing guidance. Always highlight **Boxed Warnings** and **Contraindications** prominently when present, and advise consulting a licensed physician or pharmacist for clinical decisions or dosing adjustments.

---

## Setup Instructions

### External App & Integration Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ and ensure `python` is on system `PATH`:
    - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
    - **macOS**: `brew install python`
    - **Linux**: `sudo apt install python3`
  - Uses Python's built-in standard library only (`urllib.request`, `xml.etree.ElementTree`, `json`, `argparse`; no `pip install` packages required).
- **NLM DailyMed API v2 (Keyless)**:
  - Requires outbound HTTPS access to `https://dailymed.nlm.nih.gov/dailymed/services/v2/`. Works out-of-the-box with no API keys (`properties: []`).
- **Bundled Script**: `~/.nadia/skills/medical/dailymed-labels/scripts/dailymed_lookup.py`.

---

## 1. Core Operational Workflows

### 1.1 Searching Official SPL Labels (`search`)
Search DailyMed SPL records by drug name, NDC code, or RxCUI to obtain the canonical `setid`, label title, published date, and DailyMed web URL:

```bash
python ~/.nadia/skills/medical/dailymed-labels/scripts/dailymed_lookup.py search --name "metformin" --limit 5
python ~/.nadia/skills/medical/dailymed-labels/scripts/dailymed_lookup.py search --rxcui "6809" --limit 5
python ~/.nadia/skills/medical/dailymed-labels/scripts/dailymed_lookup.py search --ndc "0069-0154-01"
```

### 1.2 Parsing HL7 SPL XML Prescribing Sections (`label`)
Download and parse an official HL7 SPL XML label by `--setid` to extract clean plain-text blocks for Boxed Warning, Indications & Usage, Dosage & Administration, Contraindications, Warnings & Precautions, Adverse Reactions, Drug Interactions, and Pregnancy/Lactation. Use `--section` to focus on specific sections:

```bash
python ~/.nadia/skills/medical/dailymed-labels/scripts/dailymed_lookup.py label --setid "<setid-uuid>"
python ~/.nadia/skills/medical/dailymed-labels/scripts/dailymed_lookup.py label --setid "<setid-uuid>" --section "boxed_warning,contraindications,drug_interactions"
```

### 1.3 Retrieving Official Pill & Package Media (`media`)
Retrieve official FDA-submitted pill, carton, and bottle label image URLs for a given SPL `setid`:

```bash
python ~/.nadia/skills/medical/dailymed-labels/scripts/dailymed_lookup.py media --setid "<setid-uuid>"
```

---

## 2. Presentation Guidelines

1. **Prioritize High-Severity Safety Sections**: If a medication carries a **Boxed Warning** (Black Box Warning), display it at the very top of your response using a clear warning callout before other sections.
2. **Cite Label Provenance**: Always include the label **Title**, **Labeler/Manufacturer**, **SPL Set ID**, **Effective/Published Date**, and the direct **DailyMed URL** (`https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=...`).
3. **Summarize Long Sections Faithfully**: FDA package inserts can be lengthy; present concise, structured bullet summaries while preserving exact clinical terminology and offering to pull full text (`--max-chars 0`) if needed.
4. **Session & Memory Hygiene**: Use `storeBriefEntry` for clinical label research briefs and `saveMemory` only when the user asks to retain medication reference notes.
