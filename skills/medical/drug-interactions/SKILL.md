---
name: drug-interactions
description: Performs multi-layer medication interaction screening, duplicate therapeutic class detection, and drug allergy cross-reactivity checks using active NLM RxNorm, NLM RxClass, and openFDA Drug Labeling APIs.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: medical
  display-name: DrugInteractionsSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory getNadiaProperty setNadiaProperty
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory, getNadiaProperty, setNadiaProperty]
properties: [nadia.prop.openfda.apiKey]
---

# Multi-Layer Drug Interactions & Safety Screening Skill (`RxNorm` + `RxClass` + `openFDA`)

This skill empowers Nadia agents to screen multi-medication regimens for potential drug-drug interactions, duplicate therapeutic classes, and allergy cross-reactivity risks.

> **API Architecture Note (Discontinued Legacy RxNav Interaction API):** The U.S. National Library of Medicine **permanently discontinued its legacy RxNav Drug-Drug Interaction API (`/REST/interaction`)** in January 2024. Accordingly, this skill does **not** rely on that retired endpoint; instead, it performs multi-layer screening across active authoritative APIs:
> 1. **NLM RxNorm** (`https://rxnav.nlm.nih.gov/REST`) — resolves each drug to canonical RxCUIs and active ingredients.
> 2. **NLM RxClass** (`https://rxnav.nlm.nih.gov/REST/rxclass`) — retrieves EPC, ATC, MoA, and VA therapeutic classes to detect duplicate therapy and class-level interaction cues.
> 3. **openFDA Drug Labeling** (`https://api.fda.gov/drug/label.json`) — retrieves official FDA SPL `boxed_warning`, `contraindications`, `drug_interactions`, and `warnings` text and cross-matches every drug pair's active ingredients and therapeutic classes with severity cues and DailyMed citations.

---

## Medical Safety & Non-Diagnostic Guardrail

> **Informational Screening Only — Not Clinical Clearance:** This skill performs automated text and class-based screening over FDA drug labels and NLM RxClass data for informational reference only. It does **not** constitute medical advice, clinical diagnosis, prescribing, or a comprehensive clinical drug-interaction database. **Absence of a detected match never guarantees a combination is safe.** Always advise consulting a licensed pharmacist or physician before combining, modifying, or discontinuing medications.

---

## Setup Instructions

### External App & Integration Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ on system `PATH` (uses Python standard library only; no `pip install` packages required).
- **Active APIs & Optional openFDA API Key (`nadia.prop.openfda.apiKey`)**:
  - NLM RxNorm and RxClass APIs are completely keyless.
  - openFDA (`https://api.fda.gov`) works keyless for light use (up to 40 requests/minute, 1,000/day). For higher rate limits, obtain a free key from [openFDA API Authentication](https://open.fda.gov/apis/authentication/) and configure it in **⚙️ System Settings ➔ Properties** (`nadia.prop.openfda.apiKey=<your-key>`) or via `setNadiaProperty` (fallback env var: `FDA_API_KEY`).
- **Bundled Script**: `~/.nadia/skills/medical/drug-interactions/scripts/interaction_check.py`.

---

## 1. Core Operational Workflows

### 1.1 Multi-Drug Interaction & Duplicate Therapy Screening (`check`)
Screen two or more medications simultaneously to resolve active ingredients, flag overlapping drug classes, and cross-match FDA label `drug_interactions`, `contraindications`, and `boxed_warning` text across all pairs:

```bash
python ~/.nadia/skills/medical/drug-interactions/scripts/interaction_check.py check --drugs "warfarin,aspirin,lisinopril"
```

### 1.2 Checking for Duplicate Therapy Classes (`duplicate-therapy`)
Compare active ingredients and RxClass (`EPC`, `ATC`, `VA`) classifications across a medication regimen to identify duplicate ingredients or overlapping therapeutic classes (e.g., two NSAIDs or two ACE inhibitors):

```bash
python ~/.nadia/skills/medical/drug-interactions/scripts/interaction_check.py duplicate-therapy --drugs "ibuprofen,naproxen,lisinopril"
```

### 1.3 Allergy & Cross-Reactivity Screening (`allergy-screen`)
Screen a candidate medication against a patient's reported drug allergies by inspecting RxClass/ingredients and FDA label `boxed_warning`, `contraindications`, and `warnings` sections for direct and class cross-reactivity cues:

```bash
python ~/.nadia/skills/medical/drug-interactions/scripts/interaction_check.py allergy-screen --drug "amoxicillin" --allergies "penicillin,sulfa"
```

---

## 2. Presentation Guidelines

1. **Order Findings by Severity Cue**: Present **HIGH** (Boxed Warning, Contraindications, bleeding/fatal/serotonin/QT cues) and **Duplicate Active Ingredient** alerts first, followed by **MODERATE** monitoring cues and **INFORMATIONAL** excerpts.
2. **Quote Official Excerpts & Source Links**: Include the matched FDA label section, brief verbatim excerpt, and the DailyMed source URL (`dailymed_url`) for every flagged pair so a pharmacist or clinician can verify immediately.
3. **State Limitations Transparently**: Explicitly note if an FDA label was not found for any drug or if no automated text match was triggered, reminding the user that automated label screening does not replace pharmacist review.
4. **Memory Integration**: Before screening, optionally check `searchMemory` for stored user allergies or current medications (if the user referenced their profile), and persist brief reports via `storeBriefEntry` when requested.
