---
name: troop-program-planner
description: Generates 7-part Scouts BSA troop meeting plans, Patrol Leaders' Council (PLC) monthly agendas, Court of Honor ceremony scripts and run-of-shows, and non-retesting Board of Review and Scoutmaster Conference discussion prompts by rank.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: scouting
  display-name: TroopProgramPlannerSkill
allowed-tools: executeSessionCommand storeBriefEntry searchMemory saveMemory
tools: [executeSessionCommand, storeBriefEntry, searchMemory, saveMemory]
properties: []
---

# Troop Program, PLC & Court of Honor Planner Skill

This skill supports `@Scoutmaster`, Senior Patrol Leaders (SPL), Patrol Leaders' Councils (PLC), and Troop Committees in running vibrant, youth-led **Scouting America (Scouts BSA)** programs—producing timed 7-part troop meeting plans, monthly PLC agendas, Court of Honor ceremony run-of-shows, and rank-tailored, non-retesting Board of Review & Scoutmaster Conference question banks.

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
- **Bundled Script**: `~/.nadia/skills/scouting/troop-program-planner/scripts/program_calendar.py`
- **Bundled Asset**: `~/.nadia/skills/scouting/troop-program-planner/assets/troop_meeting_template.md`

---

## 1. Core Operational Workflows

### 1.1 Building a 7-Part Scouts BSA Troop Meeting Plan (`meeting-plan`)
Generate a timed, youth-led 7-part troop meeting schedule (Preopening, Opening, Skills Instruction, Patrol Meetings, Interpatrol Activity, Closing, After the Meeting):

```bash
python ~/.nadia/skills/scouting/troop-program-planner/scripts/program_calendar.py meeting-plan --theme "Backcountry Navigation" --skill-topic "Map & Compass Bearings" --game "Compass Triangle Relay" --duration-min 90 --date 2026-04-14
```

### 1.2 Generating a Patrol Leaders' Council Monthly Agenda (`plc-agenda`)
Create a structured monthly PLC planning agenda aligned to the troop's upcoming campout and monthly theme:

```bash
python ~/.nadia/skills/scouting/troop-program-planner/scripts/program_calendar.py plc-agenda --month "May 2026" --upcoming-campout "Spring Backpacking Trek" --theme "Wilderness First Aid"
```

### 1.3 Scripting a Court of Honor Run-of-Show (`coh-script`)
Generate a Court of Honor ceremony summary, award totals, estimated run time, and MC script outline from inline `--ranks` / `--merit-badges` or a structured `--awards` JSON file:

```bash
python ~/.nadia/skills/scouting/troop-program-planner/scripts/program_calendar.py coh-script --season "Spring 2026" --ranks "Scout:2,Tenderfoot:3,First Class:2,Star:1" --merit-badges 18
```

### 1.4 Preparing Board of Review & Scoutmaster Conference Questions (`bor-questions`)
Retrieve rank-appropriate, **non-retesting** Board of Review and Scoutmaster Conference prompts (`scout`, `tenderfoot`, `second-class`, `first-class`, `star`, `life`, `eagle`):

```bash
python ~/.nadia/skills/scouting/troop-program-planner/scripts/program_calendar.py bor-questions --rank life
```

---

## 2. Bundled Resources

- **`assets/troop_meeting_template.md`**: Ready-to-use Markdown templates for the official 7-Part Scouts BSA Troop Meeting Plan, Patrol Leaders' Council (PLC) Monthly Agenda, Court of Honor Ceremony Script Outline, and Board of Review / Scoutmaster Conference question banks across all 7 ranks.

---

## 3. Program & Advancement Guidelines

1. **Youth-Led, Adult-Mentored**: Emphasize that the **Senior Patrol Leader (SPL)** chairs the PLC and runs troop meetings, while the Scoutmaster coaches youth leaders during Preopening and After-the-Meeting reflections.
2. **Board of Review Non-Retesting Rule**: Per the *Scouting America Guide to Advancement*, a Board of Review is **NOT** a retest of knots, first aid, or signed requirements—it is an encouraging conversation about the Scout's growth, patrol experience, Scout Oath and Law, and future goals.
3. **Calendar & Memory Persistence**: Log upcoming PLC meetings, Courts of Honor, and Boards of Review with `storeBriefEntry` and preserve monthly program themes in `saveMemory`.
