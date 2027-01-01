---
name: eagle-project-planner
description: Estimates Eagle Scout Service Project bills of materials, volunteer man-hours, and fundraising rules, builds backward-planned milestone timelines against the 18th birthday cutoff, and initializes structured 4-phase Eagle project workbooks.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: scouting
  display-name: EagleProjectPlannerSkill
allowed-tools: executeSessionCommand startProject stopProject storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, startProject, stopProject, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Eagle Scout Service Project Planner Skill

This skill supports `@Scoutmaster`, Life Scouts, Eagle Project Coaches, and troop advancement committees through every phase of the **Scouting America Eagle Scout Service Project**—from Bill of Materials budgeting and volunteer labor estimation to backward-planned timelines anchored to the candidate's 18th birthday and populated 4-phase workbook drafting.

---

## Setup Instructions

### Runtime & Dependencies

- **Python 3.10+ Runtime**:
  - Install Python 3.10+ and ensure `python` is on system `PATH`:
    - **Windows**: `winget install Python.Python.3.12` (enable *"Add python.exe to PATH"*)
    - **macOS**: `brew install python`
    - **Linux**: `sudo apt install python3`
  - Uses Python's standard library only (zero `pip install` packages required).
- **Offline Ready**: Works completely offline with no API keys (`properties: []`).
- **Bundled Script**: `~/.nadia/skills/scouting/eagle-project-planner/scripts/project_budget.py`
- **Bundled Asset**: `~/.nadia/skills/scouting/eagle-project-planner/assets/eagle_workbook_template.md`

---

## 1. Core Operational Workflows

### 1.1 Estimating Bill of Materials, Man-Hours & Fundraising Rules (`estimate`)
Calculate an itemized Bill of Materials (from `--items` or a `--materials` CSV/JSON file), contingency buffer, volunteer man-hours, and Scouting America Fundraising Application guidance:

```bash
python ~/.nadia/skills/scouting/eagle-project-planner/scripts/project_budget.py estimate --items "Lumber 2x4x8:12:8.50,Deck Screws Box:2:14.00,Exterior Stain Gal:2:38.00" --contingency-pct 15 --volunteers 10 --hours-per-volunteer 4 --planning-hours 20
```

Using a materials CSV or JSON file (`item,qty,unit_cost`):
```bash
python ~/.nadia/skills/scouting/eagle-project-planner/scripts/project_budget.py estimate --materials ./bom.csv --contingency-pct 15 --volunteers 12 --hours-per-volunteer 5 --planning-hours 25
```

### 1.2 Generating a Backward-Planned Eagle Project Timeline (`timeline`)
Backward-plan Proposal Approval, Detailed Project Plan, Fundraising, Workday, Final Report, Scoutmaster Conference, and Council Verification against a target completion date and the Scout's 18th birthday cutoff:

```bash
python ~/.nadia/skills/scouting/eagle-project-planner/scripts/project_budget.py timeline --target-date 2026-10-15 --birth-date 2009-02-20
```

### 1.3 Initializing a 4-Phase Eagle Project Workbook (`init-workbook`)
Populate the bundled Markdown template with the Scout's project details into the active troop project workspace:

```bash
python ~/.nadia/skills/scouting/eagle-project-planner/scripts/project_budget.py init-workbook --scout-name "Candidate Name" --project-title "Community Trailhead Kiosk" --beneficiary "Local Parks Department" --output ./eagle_project_workbook.md
```

---

## 2. Bundled Resources

- **`assets/eagle_workbook_template.md`**: Complete Markdown starter template covering all four official Scouting America Eagle Scout Service Project phases:
  1. **Project Proposal** (Beneficiary, Concept, Leadership Plan, Materials, Permits/Safety, Approval Signatures)
  2. **Project Plan** (Design Drawings, BOM, Tools, SAFE Checklist, Volunteer Roster, Contingency Plan)
  3. **Fundraising Application Checklist** (Exemption vs. Council approval criteria, donor receipting, surplus funds handling)
  4. **Final Project Report, Leadership Reflection & Eagle Board of Review Preparation Checklist**

---

## 3. Policy, Safety & Presentation Guidelines

1. **No Work Before Proposal Approval**: Emphasize that **no fundraising and no physical project work** may begin until the Proposal is signed by the Beneficiary, Unit Leader, Unit Committee, and Council/District representative.
2. **Scout-Led Ownership**: Guide the Life Scout to lead, plan, and delegate rather than having adults execute the project. All Scouting America *Guide to Safe Scouting* power-tool age restrictions and SAFE Checklist rules apply on project workdays.
3. **Workspace Hygiene**: Open the troop workspace with `startProject` before generating workbook files, log approval deadlines via `storeBriefEntry`, persist project milestones with `saveMemory`, and close with `stopProject`.
