---
name: pill-identifier
description: Identifies unknown solid dosage forms (tablets and capsules) by physical imprint code, color, and shape using openFDA SPL product metadata and NLM DailyMed, and resolves 10-digit or 11-digit National Drug Codes (NDC) via openFDA and NLM RxNorm.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: medical
  display-name: PillIdentifierSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory getNadiaProperty setNadiaProperty
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory, getNadiaProperty, setNadiaProperty]
properties: [nadia.prop.openfda.apiKey]
---

# Pill Imprint & NDC Identification Skill (`openFDA` + `DailyMed` + `RxNorm`)

This skill empowers Nadia agents to identify loose tablets or capsules from their physical **imprint code**, **color**, and **shape** via official FDA Structured Product Labeling (`spl_product_data_elements`) and DailyMed metadata, and to decode exact **10-digit or 11-digit National Drug Codes (NDC)** from prescription bottles or blister packs using openFDA and NLM RxNorm.

---

## Medical Safety & Non-Diagnostic Guardrail

> **Informational Reference Only — Confirm Before Ingestion:** Automated imprint and appearance lookups are provided strictly for informational reference and do **not** constitute medical advice, diagnosis, or definitive dispensing verification. Many medications share similar colors, shapes, or partial imprints, and counterfeit pills may mimic legitimate markings. **Never advise a user to take an unidentified pill based solely on a text match.** Always instruct the user to confirm visual appearance against official DailyMed pill imagery and verify with a licensed pharmacist or physician (or contact Poison Control at `1-800-222-1222` in the U.S. for suspected accidental ingestion).

---

## Setup Instructions

### External App & Integration Setup

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ on system `PATH` (uses Python standard library only; no `pip install` packages required).
- **APIs & Optional openFDA API Key (`nadia.prop.openfda.apiKey`)**:
  - NLM DailyMed and NLM RxNorm APIs are keyless.
  - openFDA (`https://api.fda.gov`) works keyless for light usage. For higher rate limits, register a free key at [openFDA API Authentication](https://open.fda.gov/apis/authentication/) and configure `nadia.prop.openfda.apiKey` in **⚙️ System Settings ➔ Properties** or via `setNadiaProperty` (fallback env var: `FDA_API_KEY`).
- **Bundled Script**: `~/.nadia/skills/medical/pill-identifier/scripts/pill_id.py`.

---

## 1. Core Operational Workflows

### 1.1 Identifying a Pill by Imprint, Color & Shape (`imprint`)
Search FDA SPL product data elements by imprint code (plus optional color and shape) with automatic fallback tiers if an exact multi-attribute query returns no matches:

```bash
python ~/.nadia/skills/medical/pill-identifier/scripts/pill_id.py imprint --imprint "L484" --color "WHITE" --shape "OVAL" --limit 5
python ~/.nadia/skills/medical/pill-identifier/scripts/pill_id.py imprint --imprint "M365" --limit 10
```

### 1.2 Resolving a 10-Digit or 11-Digit NDC Code (`ndc`)
Decode a package or product National Drug Code from a medication label into exact brand/generic name, active ingredients and strengths, dosage form, route, labeler/manufacturer, RxCUI, and DailyMed URL:

```bash
python ~/.nadia/skills/medical/pill-identifier/scripts/pill_id.py ndc --ndc "0069-0154-01"
python ~/.nadia/skills/medical/pill-identifier/scripts/pill_id.py ndc --ndc "00069015401"
```

---

## 2. Presentation Guidelines

1. **Present Candidate Matches in a Structured Table**: Display **Brand / Generic Name**, **Active Ingredient(s) & Strength**, **Manufacturer / Labeler**, **NDC**, and a clickable **DailyMed Link** for visual verification.
2. **Recommend Visual Confirmation**: When returning `imprint` candidates, always note the `match_tier` (e.g., whether color/shape matched exactly or fell back to imprint-only) and offer to fetch official pill images via `dailymed-labels` (`media --setid <set_id>`).
3. **Clarify Ambiguous Imprints**: Remind the user to check both sides of the tablet/capsule (front and back markings, score lines, and exact capitalization/spacing) if multiple candidates appear.
4. **Memory & Brief Integration**: Use `storeBriefEntry` to log verified NDC lookups if compiling a medication reconciliation brief.
