---
name: scouting-advancement-and-outing-plan-audit
description: Audits newly uploaded Scouting America troop activity plans or advancement reports against master troop plans, individual Scout roadmaps, and Scoutbook exports, then persists prioritized action queues to the system brief and long-term memory. Trigger when a `scout` / `report_uploaded` event fires or when asked to evaluate Trail to Eagle progress and synchronize troop outing calendars.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: productivity
  display-name: ScoutingAdvancementAndOutingPlanAuditSkill
  self-generated: true
  generated-by: Scoutmaster
allowed-tools: getBriefEntries startProject searchMemory getCurrentDateTime storeBriefEntry saveMemory stopProject
tools: [getBriefEntries, startProject, searchMemory, getCurrentDateTime, storeBriefEntry, saveMemory, stopProject]
---

# Scouting Advancement & Outing Plan Audit

This skill codifies a repeatable, end-to-end Scoutmaster audit workflow for evaluating uploaded troop activity calendars and advancement reports against master advancement trackers, individual Scout roadmaps, and whiteboard plans. It ensures temporal accuracy (tenure clocks, registration windows, and stale Scoutbook PDF detection), verifies Scouting America policy compliance, and persists structured follow-up items into Nadia's brief and long-term memory before cleanly closing the project workspace.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill when any of the following conditions occur:
- An automated event notification matches `SCOUTING ADVANCEMENT / OUTING EVENT` with `Category: scout` and `Event Type: report_uploaded` (for example, an uploaded `*_activities_plan.md`, `troop_advancement_report.md`, or updated Scoutbook export inside a troop project directory).
- A user or parent agent asks to evaluate Trail to Eagle progress, audit an annual troop calendar for advancement bottlenecks, or synchronize outing schedules with rank/merit badge timelines.
- **Configuration Properties (`nadia.prop.*`)**: No external API keys or credentials are required for this skill (`properties: []`). If troop-specific integrations or defaults are added later, they MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.scout.troop_project`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Anchor Current Time & Retrieve Prior State**:
   - Call `getCurrentDateTime` first to establish the exact reference date and time. Use this timestamp to calculate days until registration windows, Board of Review (BoR) eligibility dates, rolling 2-year Order of the Arrow (OA) camping windows, 18th-birthday cutoffs, and Scoutbook PDF export staleness.
   - Call `getBriefEntries` to inspect existing open brief entries (such as `scout_advancement_todo`) and avoid duplicating already-queued deadlines.
   - Call `searchMemory` with a troop-scoped query (e.g., `"Troop <number> scouts advancement outings <year> activities plan"`) to recall prior advancement snapshots, pending Scoutbook hygiene tasks, and adult leadership constraints.

2. **Step 2 - Open the Troop Project Context**:
   - Call `startProject` using the target troop project name derived from the event path (e.g., `Scout_Troop` from `...\projects\Scout_Troop`).
   - Confirm `"success": true` so the sandbox context is scoped to the troop project folder containing the uploaded document and master reference files.

3. **Step 3 - Cross-Document Synchronization & Advancement Audit**:
   - Compare the newly uploaded plan/report (e.g., `2027_activities_plan.md`) against all master troop artifacts in the project folder:
     - Master advancement report (e.g., `troop_advancement_report.md`)
     - Master troop plan (e.g., `troop_plan.md`)
     - Individual Scout roadmaps and Scoutbook PDF export timestamps
     - Planning boards (e.g., `Troop.whiteboard`)
   - **Evaluate Plan-Level Synchronization**:
     - *Zero-Overlap Advancement Pairing*: Verify that classroom/counselor-heavy Eagle merit badges and partials are routed to council Merit Badge Colleges/clinics while aquatics, ecology, and outdoor Eagle badges are reserved for Summer Camp.
     - *Camping & Trail Capacity*: Sum planned weekend campout nights plus summer camp nights and trail mileage to confirm margin for `Camping MB` (20 nights), rolling 2-year OA camping eligibility (15 nights), and NOAA awards.
     - *Chronological Sequencing*: Check that service and conservation outings occur *after* prerequisite rank Boards of Review when Scouts need post-rank service hours (e.g., post-First Class hours counting toward `Star Req 4`).
   - **Evaluate Scout-by-Scout Trail to Eagle Bottlenecks**:
     - Reconcile total Merit Badges, Eagle-required badge versions (e.g., `v2026` requirements), and open partials.
     - Audit time-boxed clocks: Position of Responsibility (POR) start dates and tenure windows, `Personal Fitness` (12-week), `Family Life` (90-day), and `Personal Management` (13-week) tracking periods.
     - Flag stale Scoutbook PDF exports (report exact days since last export) and unlogged recent campouts or sign-offs.
     - Audit 18+ Scout-to-Adult transitions: verify Adult YPT / Safeguarding Youth training, ASM/UCSR registration, pre-18 award/palm back-recording, separate 18+ tenting, and Scouting America's `21+` Two-Deep leadership requirement.

4. **Step 4 - Persist Action Queue & Long-Term Memory**:
   - Call `storeBriefEntry` to log the consolidated, time-bound immediate action queue (e.g., under topic/category `scout_advancement_todo`) covering open registration windows, Scoutbook Plus hygiene tasks, upcoming decision meetings, and gear shakedowns.
   - Call `saveMemory` to persist the verified Scout-by-Scout advancement baseline, key 2027/annual milestone dates, and open bottlenecks so subsequent events can diff progress accurately.

5. **Step 5 - Close Project Workspace & Deliver Structured Report**:
   - Call `stopProject` to release the active project sandbox context cleanly.
   - Present a concise, structured evaluation to the user containing:
     1. **Plan Strength & Synchronization Verdict** (pairing, camping/trail capacity, sequencing).
     2. **Scout-by-Scout Trail to Eagle Table** (Current Status & PDF date, Outing & Advancement Path, Key Watch Items).
     3. **Immediate Action Queue** (chronological checklist with exact dates, deadlines, and registration portals).

---

## 3. Tool & Command Reference

- `getCurrentDateTime()`: No required arguments. Returns `current_time` (`YYYY-MM-DD HH:MM:SS`) used for deadline countdowns, tenure math, and PDF staleness checks.
- `getBriefEntries(...)`: Retrieves active brief items before writing updates to prevent duplicate action items.
- `searchMemory(query)`: Queries long-term memory for prior troop advancement state, scout roadmaps, and outing history.
- `startProject(projectName)`: Sets active sandbox context to the troop project directory (e.g., `Scout_Troop`).
- `storeBriefEntry(...)`: Stores the prioritized action checklist (e.g., category `scout_advancement_todo`) and returns `{"success": true, "id": <entry_id>}`.
- `saveMemory(...)`: Persists durable troop advancement baselines, milestones, and bottlenecks to long-term memory.
- `stopProject()`: Closes the active project workspace context after reading and auditing project files.

---

## 4. Edge Cases & Guardrails

- **Always Close Project Context**: Ensure `stopProject` is called at the end of the workflow—even if no urgent discrepancies are found—so subsequent unrelated tasks do not inherit the troop project sandbox.
- **Empty Memory / Brief Cold Start**: If `getBriefEntries` returns `[]` or `searchMemory` returns `count: 0`, treat the project workspace files as the authoritative source of truth and seed both the brief and long-term memory from the audited files.
- **Stale Scoutbook Exports**: Never assume a Scout's advancement status is current without checking the export date on their individual PDF. Explicitly flag any PDF older than ~30 days and add a Scoutbook Plus re-export task to the Immediate Action Queue.
- **Youth Protection & Two-Deep Compliance**: Always distinguish between 18–20-year-old adult leaders/alumni (who require Adult YPT/Safeguarding Youth training and separate adult tenting) and `21+` registered adult leaders required to satisfy Scouting America's Two-Deep Leadership minimum on every outing.
- **Time-Boxed Merit Badge & POR Clocks**: Double-check counselor prework start dates and POR appointment dates in Scoutbook Plus before projecting Board of Review dates; a 1-month delay in logging a POR start date directly shifts the earliest eligible BoR window.
