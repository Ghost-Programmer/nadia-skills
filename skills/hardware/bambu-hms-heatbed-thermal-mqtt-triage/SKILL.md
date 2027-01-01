---
name: bambu-hms-heatbed-thermal-mqtt-triage
description: Diagnoses Bambu Lab 3D printer HMS thermal sensor anomalies (such as HMS_0300_0D00_0002_000A) and co-occurring MQTT authentication/mode mismatches (HMS_0500_0500_0001_0007) by correlating live telemetry, stored error logs, and episodic incident history to produce safety lockout guidance, physical NTC verification steps, and persisted audit records. Trigger whenever a Bambu printer raises an HMS thermal sensor alert, intermittent 0°C temperature dropouts, or simultaneous HMS hardware and MQTT verification warnings.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: hardware
  display-name: BambuHmsHeatbedThermalMqttTriageSkill
  self-generated: true
  generated-by: 3D Printer
allowed-tools: getPrinterStats getPrinterErrorAnalyses getSkillInstructions searchMemory getCurrentDateTime storePrinterErrorAnalysis storeBriefEntry updateMemory
tools: [getPrinterStats, getPrinterErrorAnalyses, getSkillInstructions, searchMemory, getCurrentDateTime, storePrinterErrorAnalysis, storeBriefEntry, updateMemory]
---

# Bambu HMS Heatbed Thermal Sensor & Co-Occurring MQTT Alert Triage

This skill codifies a reproducible, multi-step hardware alert triage workflow for Bambu Lab 3D printers (e.g., P1S) when Health Management System (HMS) thermal anomalies occur alongside or independently of MQTT verification errors. Standard `bambu` skill documentation covers basic monitoring and job control, whereas this procedure adds longitudinal telemetry comparison (detecting intermittent ambient-to-`0.0°C` dropouts), dual-code root-cause isolation, AC-mains safety lockout protocols, NTC thermistor verification, and end-to-end persistence across printer error analyses, daily briefs, and episodic memory.

---

## 1. Trigger Conditions & Problem Signatures

- Automated hardware alerts or user reports with `Event Category: printer` and `Alert Type: hms_error`.
- Active HMS code **`HMS_0300_0D00_0002_000A`** (raw code `131082`: *Heatbed thermal sensor anomaly*).
- Co-occurring HMS code **`HMS_0500_0500_0001_0007`** (raw code `65543`: *MQTT command verification failed (authentication/cloud mode mismatch)*).
- Telemetry anomalies while idle or printing:
  - `bed_temp` toggling between `0.0°C` and ambient room temperature (e.g., `~25°C`), indicating an intermittent open-circuit or harness/connector fault.
  - `nozzle_temp` reporting `0.0°C` despite normal `chamber_temp` (requiring disambiguation between stale MQTT telemetry and a physical toolhead NTC fault).
  - Rapidly escalating `occurrences` counts across active HMS records.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab. (Printer LAN Access Codes and connection profiles are configured in Nadia's Bambu printer settings; no extra custom `nadia.prop.*` keys are required by default.)

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Collect Live Telemetry, Error History, Skill Context, and Timestamp**:
   - Call `getPrinterStats` for the target printer `ip` to capture `current_state`, `bed_temp`, `nozzle_temp`, `chamber_temp`, target temperatures, fan speeds, active filename/progress, AMS trays, and active `hms_errors`.
   - Call `getPrinterErrorAnalyses` for the target `ip` to retrieve full active/recorded error counts, raw codes, `occurrences`, `first_detected` / `last_detected` timestamps, and whether prior diagnoses (`has_analysis`) exist.
   - Call `getSkillInstructions` for `bambu` if needed to confirm base printer guidelines and safety constraints.
   - Call `searchMemory` with the printer IP and HMS error code/keywords (e.g., `"<printer_ip> Bambu printer HMS_0300_0D00_0002_000A heatbed thermal sensor"`) to retrieve prior incidents and baseline temperature readings.
   - Call `getCurrentDateTime` to stamp the diagnostic report and updated records accurately.

2. **Step 2 - Safety State Assessment & Root-Cause Correlation**:
   - **Evaluate Thermal/Print Lockout**:
     - Inspect `current_state` and `bed_target_temp` / `nozzle_target_temp`.
     - If `current_state` is `Idle` and targets are `0.0°C`, no emergency job abort is needed, but enforce an immediate **Heating & Printing Lockout** until the heatbed thermal circuit is inspected.
     - If a print job or heating cycle is actively running while a thermal sensor anomaly fires, flag immediate pause/stop intervention (using `pausePrintJob` / `stopPrintJob` via `bambu` skill controls) to prevent thermal runaway trips or mid-print failures.
   - **Compare Against Prior Episodic Memory**:
     - Check whether `bed_temp` shifted between `0.0°C` and ambient (e.g., `0.0°C` in an earlier incident vs. `25.0625°C` now) and whether `occurrences` jumped over a short window. An intermittent `0.0°C`-to-ambient shift while idle points strongly to a loose MC-board/heatbed NTC connector, Z-axis cable harness fatigue/pinching, or a cracked thermistor solder joint rather than a permanently blown board.
   - **Disambiguate Secondary Telemetry & Co-Occurring MQTT Errors**:
     - If `nozzle_temp` reads `0.0°C` while `chamber_temp` is normal ambient and `HMS_0500_0500_0001_0007` is active, note that `0.0°C` may be stale/unpopulated telemetry from the MQTT auth/mode mismatch rather than a failed toolhead thermistor—instruct the operator to verify live bed and nozzle temperatures directly on the printer's front LCD.
     - Attribute `HMS_0500_0500_0001_0007` (`65543`) to a mismatch in the 8-character LAN Access Code, TLS credentials, or LAN-Only vs. Bambu Cloud operating mode.

3. **Step 3 - Produce Structured Remediation & Physical Verification Plan**:
   - **Mains Power Isolation**: Direct the user to power off the rear switch and **unplug the AC power cord** before opening any panels (Bambu P1S/X1C heatbeds use mains-voltage AC heating).
   - **Connector & Harness Inspection**: Remove the rear panel to access the **MC (Motion Controller) board**; unplug, inspect pins for corrosion/backing-out, and firmly reseat the heatbed NTC connector (and under-bed interface plug); inspect the flexible heatbed harness along the Z-axis channel and strain relief for rubbing, kinks, or insulation wear.
   - **Multimeter Resistance Check (NTC Thermistor)**: With the NTC connector disconnected from the MC board, measure resistance across the two thermistor pins at ~25°C ambient. Expect **~100 kΩ** (decreasing smoothly when gently warmed by hand). Flex the harness near the strain relief while watching the meter; spikes to `OL` (open circuit) or drops to `~0 Ω` confirm a broken conductor or failing thermistor requiring cable or heatbed assembly replacement.
   - **MQTT Credential & Mode Reconciliation**: On the printer LCD (**Settings → WLAN / LAN Only Mode**), confirm active mode (LAN-Only vs. Bambu Cloud) and current 8-character Access Code, then update Nadia's stored printer configuration and reconnect MQTT.

4. **Step 4 - Persist Diagnostic Records & Validate Return-to-Service Criteria**:
   - Call `storePrinterErrorAnalysis` for each active HMS error code (e.g., `HMS_0300_0D00_0002_000A` and `HMS_0500_0500_0001_0007`) so `diagnosed_errors_count` and analysis previews are saved for future lookups.
   - Call `storeBriefEntry` (using `category: "3d_printer"` and `code: "hms_error_alert"`) to surface the alert, lockout status, and remediation summary in the user's daily brief.
   - Call `updateMemory` on the existing printer incident memory record (when `searchMemory` returned a match) to record the updated timestamp, occurrence delta, intermittent temperature transition, and diagnosis.
   - **Return-to-Service Validation**: Instruct the operator to reassemble panels, power-cycle the printer to clear latched HMS warnings, verify both bed and nozzle temperatures match ambient on the front LCD, and run a **supervised low-temp bed preheat test (40°C → 50°C)** while confirming smooth temperature ramp-up and zero recurring HMS alerts before resuming normal printing.

---

## 3. Tool & Command Reference

- `getPrinterStats`:
  - **Purpose**: Fetch live printer state, temperatures (`bed_temp`, `nozzle_temp`, `chamber_temp`, targets), fans, progress, AMS trays, and active `hms_errors`.
  - **Key Input**: Printer `ip` (e.g., `"192.168.86.108"`).
- `getPrinterErrorAnalyses`:
  - **Purpose**: Retrieve persisted HMS error records, occurrence counts, detection windows (`first_detected`, `last_detected`), raw codes, and existing analysis state (`has_analysis`).
  - **Key Input**: Printer `ip`.
- `getSkillInstructions`:
  - **Purpose**: Load base `bambu` skill operational rules when confirming network approval, monitoring, or print-control procedures.
  - **Key Input**: Skill name `"bambu"`.
- `searchMemory`:
  - **Purpose**: Look up prior hardware incidents for the same printer IP and HMS code to detect intermittent faults and rising occurrence trends.
  - **Key Input**: Query combining printer IP, model, HMS code, and subsystem keywords.
- `getCurrentDateTime`:
  - **Purpose**: Obtain exact local timestamp for telemetry tables, daily brief entries, and episodic memory updates.
- `storePrinterErrorAnalysis`:
  - **Purpose**: Persist root-cause diagnosis and remediation notes per active HMS code on the target printer.
- `storeBriefEntry`:
  - **Purpose**: Log an actionable summary entry to the daily brief (`category: "3d_printer"`, `code: "hms_error_alert"`).
- `updateMemory`:
  - **Purpose**: Update the existing episodic memory ID (`hardware_incident`) with the latest telemetry shift, occurrence counts, and remediation status.

---

## 4. Edge Cases & Guardrails

- **High-Voltage AC Heatbed Safety**: Never recommend inspecting the MC board, heatbed wiring, or NTC connectors with the printer plugged in. Always instruct the user to turn off the rear power switch **and unplug the AC mains cord** before removing the rear panel.
- **Duplicate HMS vs. Raw Code Entries**: `getPrinterErrorAnalyses` may list both the formatted HMS code (`HMS_0300_0D00_0002_000A`, `HMS_0500_0500_0001_0007`) and its corresponding numeric raw code (`131082`, `65543`) as separate records (e.g., 4 recorded errors representing 2 distinct faults). Group them by fault pair in the diagnosis table to avoid double-counting root causes, and store analyses against the canonical HMS codes.
- **Idle vs. Active Print Handling**: Do not issue unnecessary `pausePrintJob` or `stopPrintJob` calls when `current_state` is already `Idle` with `0.0°C` targets; clearly report that the printer is safely idle while maintaining a strict heating/printing lockout.
- **Stale `0.0°C` Nozzle Readings Under MQTT Failure**: When `HMS_0500_0500_0001_0007` co-occurs with `nozzle_temp: 0.0°C`, do not immediately diagnose a dual thermistor failure—require a direct LCD temperature reading on the printer first to separate telemetry staleness from hardware failure.
- **Unapproved Network Guard**: If `getPrinterStats` returns `status: "unapproved_network"`, stop attempting live socket queries and inform the user that network approval is required before live telemetry can be refreshed.
- **No Unsupervised High-Temp Testing**: Always require a supervised low-temperature preheat test (40°C → 50°C) after connector reseating before approving full-temperature prints.
