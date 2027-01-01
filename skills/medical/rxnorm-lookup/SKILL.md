---
name: rxnorm-lookup
description: Normalizes medication names using the NLM RxNorm and RxClass REST APIs to resolve canonical RxCUI identifiers, active ingredients, brand/generic drug relationships, NDC mappings, and ATC/EPC/MoA/PE/VA therapeutic classes.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: medical
  display-name: RxnormLookupSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# RxNorm & RxClass Medication Normalization Skill (`NLM RxNav`)

This skill empowers Nadia agents to normalize brand and generic drug names through the **[U.S. National Library of Medicine (NLM) RxNorm & RxClass REST APIs](https://lhncbc.nlm.nih.gov/RxNav/APIs/index.html)**, resolving canonical RxCUI concepts, active ingredients, dosage forms, strengths, National Drug Codes (NDCs), and pharmacological classifications (ATC, EPC, MoA, PE, and VA classes).

---

## Medical Safety & Non-Diagnostic Guardrail

> **Informational Reference Only — Not Medical Advice:** This skill retrieves authoritative pharmaceutical nomenclature and classification data from the U.S. National Library of Medicine (NLM) strictly for informational and reference purposes. It does **not** constitute medical advice, clinical diagnosis, prescribing, or therapeutic substitution approval. Always advise users to consult a licensed physician or pharmacist before starting, stopping, substituting, or adjusting any medication.

---

## Setup Instructions

### External App & Integration Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ and ensure `python` is on system `PATH`:
    - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
    - **macOS**: `brew install python`
    - **Linux**: `sudo apt install python3`
  - Uses Python's built-in standard library only (no `pip install` packages required).
- **NLM RxNav REST API (Keyless)**:
  - Requires outbound HTTPS access to `https://rxnav.nlm.nih.gov/REST`. Works out-of-the-box with no API keys (`properties: []`).
- **Bundled Script**: `~/.nadia/skills/medical/rxnorm-lookup/scripts/rxnorm_lookup.py`.

---

## 1. Core Operational Workflows

### 1.1 Resolving a Drug Name to Canonical RxCUI (`search`)
Resolve a generic or brand medication name to its canonical RxCUI, RxNorm name, and term type (`TTY`), automatically falling back to NLM's approximate spelling matcher if no exact match exists:

```bash
python ~/.nadia/skills/medical/rxnorm-lookup/scripts/rxnorm_lookup.py search --name "lisinopril" --limit 5
```

### 1.2 Inspecting Ingredients, Brands, Generics & Strengths (`details`)
Retrieve full RxNorm concept properties alongside related active ingredients (`IN`), brand names (`BN`), generic clinical drugs (`SCD`), and branded clinical drugs (`SBD`):

```bash
python ~/.nadia/skills/medical/rxnorm-lookup/scripts/rxnorm_lookup.py details --rxcui "29046"
```

### 1.3 Mapping RxCUI ↔ National Drug Codes (`ndc`)
List active NDC codes associated with an RxCUI, or inspect the status and history of a specific 10-digit or 11-digit NDC:

```bash
python ~/.nadia/skills/medical/rxnorm-lookup/scripts/rxnorm_lookup.py ndc --rxcui "314076" --limit 25
python ~/.nadia/skills/medical/rxnorm-lookup/scripts/rxnorm_lookup.py ndc --ndc "0069-0154-01"
```

### 1.4 Looking Up Therapeutic & Pharmacologic Classes (`classes`)
Retrieve ATC, Established Pharmacologic Class (EPC), Mechanism of Action (MoA), Physiologic Effect (PE), and VA Drug Classes by `--rxcui` or `--name`:

```bash
python ~/.nadia/skills/medical/rxnorm-lookup/scripts/rxnorm_lookup.py classes --name "atorvastatin"
python ~/.nadia/skills/medical/rxnorm-lookup/scripts/rxnorm_lookup.py classes --rxcui "83367"
```

---

## 2. Presentation Guidelines

1. **Lead with Canonical Identity**: Always present the resolved **RxCUI**, canonical **RxNorm Name**, **Term Type (`TTY`)**, and **Active Ingredient(s)** clearly before listing related strengths or NDCs.
2. **Group Drug Classes Clearly**: Organize RxClass output into readable categories (**Established Pharmacologic Class (EPC)**, **Mechanism of Action (MoA)**, **ATC**, and **VA Class**) and avoid dumping raw duplicate codes.
3. **Cross-Skill Chaining**: Pass resolved `rxcui` values directly into `dailymed-labels` (`--rxcui`) or `patient-drug-guide` (`--rxcui`) for official FDA labeling or plain-language patient guides.
4. **Memory & Brief Persistence**: Check `searchMemory` for known user medications when context is helpful, and store verified reference summaries with `storeBriefEntry` or `saveMemory` only when explicitly requested by the user.
