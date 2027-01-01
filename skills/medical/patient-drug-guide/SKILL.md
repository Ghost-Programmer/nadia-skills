---
name: patient-drug-guide
description: Retrieves plain-language patient drug monographs from NLM MedlinePlus Connect, national average pharmacy acquisition cost (NADAC) pricing benchmarks from CMS Medicaid, and brand/generic equivalents with available strengths via NLM RxNorm.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: medical
  display-name: PatientDrugGuideSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Patient Drug Guide, Generics & NADAC Pricing Skill (`MedlinePlus` + `CMS NADAC` + `RxNorm`)

This skill empowers Nadia agents to provide accessible, plain-language patient medication education from **[NLM MedlinePlus Connect](https://medlineplus.gov/medlineplus-connect/)**, look up federal pharmacy cost benchmarks from **[CMS Medicaid NADAC (National Average Drug Acquisition Cost)](https://data.medicaid.gov/)**, and map brand-name drugs to generic equivalents and available strengths/dosage forms via **NLM RxNorm** — all 100% keyless.

---

## Medical Safety & Non-Diagnostic Guardrail

> **Informational Reference Only — Not Medical Advice:** Patient drug guides, generic equivalence lists, and CMS NADAC pricing data are provided strictly for consumer education and reference. They do **not** constitute medical advice, diagnosis, prescribing, or formal bioequivalence/formulary authorization (refer to the FDA Orange Book and a licensed pharmacist for therapeutic equivalence ratings). NADAC reflects average pharmacy acquisition cost per unit and is **not** a guaranteed retail cash price or insurance copay. Always advise consulting a licensed physician or pharmacist before changing medications or dosing.

---

## Setup Instructions

### External App & Integration Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ on system `PATH` (uses Python standard library only; no `pip install` packages required).
- **Public Government Health APIs (Keyless)**:
  - Requires outbound HTTPS access to `https://rxnav.nlm.nih.gov/REST`, `https://connect.medlineplus.gov/service`, and `https://data.medicaid.gov/api/1/`. Works out-of-the-box with no API keys (`properties: []`).
- **Bundled Script**: `~/.nadia/skills/medical/patient-drug-guide/scripts/patient_drug_guide.py`.

---

## 1. Core Operational Workflows

### 1.1 Fetching Plain-Language Patient Drug Guides (`guide`)
Resolve a medication name (or pass an `--rxcui`) to retrieve consumer-friendly drug monographs, plain-language summaries, and official MedlinePlus URLs:

```bash
python ~/.nadia/skills/medical/patient-drug-guide/scripts/patient_drug_guide.py guide --name "metformin"
python ~/.nadia/skills/medical/patient-drug-guide/scripts/patient_drug_guide.py guide --rxcui "6809"
```

### 1.2 Looking Up CMS Medicaid NADAC Cost Benchmarks (`pricing`)
Query CMS Medicaid's National Average Drug Acquisition Cost (NADAC) dataset by drug name or 11-digit NDC to retrieve unit acquisition cost, pricing unit (`EA`, `ML`, `GM`), Rx vs. OTC status, and effective date:

```bash
python ~/.nadia/skills/medical/patient-drug-guide/scripts/patient_drug_guide.py pricing --name "lisinopril" --limit 10
python ~/.nadia/skills/medical/patient-drug-guide/scripts/patient_drug_guide.py pricing --ndc "00093005801"
```

### 1.3 Finding Brand/Generic Equivalents & Strengths (`generics`)
Identify active ingredients, associated brand names, and available generic (`SCD`) and branded (`SBD`) strengths and dosage forms via RxNorm:

```bash
python ~/.nadia/skills/medical/patient-drug-guide/scripts/patient_drug_guide.py generics --name "Lipitor" --limit 20
```

---

## 2. Presentation Guidelines

1. **Use Clear, Patient-Friendly Language**: Summarize MedlinePlus Connect guides in approachable, jargon-free sections (what it is used for, key usage reminders, and the direct official MedlinePlus URL for full reading).
2. **Contextualize NADAC Pricing Properly**: Always present **NDC Description**, **NADAC per Unit** (with currency and pricing unit, e.g., `$0.024 / EA`), **Rx/OTC**, and **Effective Date**, and clarify that retail pharmacy prices also include dispensing fees and insurance/PBM plan terms.
3. **Distinguish Active Ingredient vs. Brand**: When presenting `generics` output, clearly display the canonical **Active Ingredient(s)**, common **Brand Names**, and representative **Generic Strengths/Forms** in a clean table.
4. **Memory & Brief Integration**: Save helpful medication education summaries via `storeBriefEntry` when preparing a patient care brief, or `saveMemory` if the user explicitly asks to remember a drug note.
