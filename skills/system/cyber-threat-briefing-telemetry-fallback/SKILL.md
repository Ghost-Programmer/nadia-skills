---
name: cyber-threat-briefing-telemetry-fallback
description: Recovers and completes the Daily Cyber Threat Briefing when primary Nadia telemetry tools fail due to the CISA XML JAXP 100k entity-size crash (JAXP00010003), unconfigured Cloudflare Radar API tokens, empty EuRepoC summaries, or an empty security watchlist. Trigger when executing cyber-threat-briefing and one or more native security feeds return errors or zero records.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: system
  display-name: CyberThreatBriefingTelemetryFallbackSkill
  self-generated: true
  generated-by: Cybersecurity Analyst
allowed-tools: getCurrentDateTime searchMemory cisaGetKevSummary cisaGetAdvisories cloudflareRadarGetOutages cloudflareRadarGetLayer7Attacks eurepocGetSummary storeBriefEntry saveMemory
tools: [getCurrentDateTime, searchMemory, cisaGetKevSummary, cisaGetAdvisories, cloudflareRadarGetOutages, cloudflareRadarGetLayer7Attacks, eurepocGetSummary, storeBriefEntry, saveMemory]
---

# Cyber Threat Briefing Telemetry Fallback

Resolves multi-source tool degradation during Daily Cyber Threat Briefing runs so the Cybersecurity Analyst can still deliver a verified, BLUF-structured, archived security briefing without stalling or omitting required sections. This workflow codifies deterministic recovery paths for the `cisaGetAdvisories` JAXP XML entity limit crash, missing Cloudflare Radar API credentials, empty `eurepocGetSummary` responses, and unpopulated memory watchlists.

---

## 1. Trigger Conditions & Problem Signatures

Activate this fallback workflow when running a cyber threat briefing and encountering any combination of the following error or degradation signatures:

- **CISA Advisories JAXP Entity Limit Crash (`cisaGetAdvisories`)**:
  - `{"status":"ERROR","message":"Failed to fetch CISA advisories: JAXP00010003: The length of entity \"[xml]\" is \"100,001\" that exceeds the \"100,000\" limit set by \"jdk.xml.maxGeneralEntitySizeLimit\"."}`
- **Cloudflare Radar Unconfigured Token (`cloudflareRadarGetOutages` / `cloudflareRadarGetLayer7Attacks`)**:
  - `{"status":"ERROR","message":"Cloudflare Radar API token is not configured. Set nadia.prop.cloudflare.radar.apiToken in Settings -> Properties."}`
- **Empty EuRepoC Summary (`eurepocGetSummary`)**:
  - Tool succeeds but returns `0` incident records or an empty dataset during active threat windows.
- **Empty Monitored Tech Stack Watchlist (`searchMemory`)**:
  - Query `"monitored vendors tech stack security watchlist"` returns `{"count":0,"memories":[]}`.
- **Configuration Properties (`nadia.prop.*`)**:
  - Any settings, API keys, or credentials required by this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.
  - Primary property checked by Cloudflare Radar tools: `nadia.prop.cloudflare.radar.apiToken`. When absent, do not halt the briefing—execute the public telemetry fallback below and surface a setup reminder in the briefing's Next Actions section.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification**:
   - Call `getCurrentDateTime` to establish the exact briefing timestamp and remediation-window boundaries (due today, newly overdue, and upcoming 7-day CISA BOD deadlines).
   - Call `searchMemory` with query `"monitored vendors tech stack security watchlist"`.
   - If `count == 0`, switch from vendor-filtered triage to global risk-tier triage (Priority 0: Known Ransomware Use + newly added zero-days due today; Priority 1: newly overdue and upcoming 7-day KEVs; Non-KEV Critical Watch: unpatched critical vendor advisories).

2. **Step 2 - Parallel Native Telemetry Sweep & Fault Classification**:
   - Execute the standard sweep in parallel: `cisaGetKevSummary`, `cisaGetAdvisories`, `cloudflareRadarGetOutages`, `cloudflareRadarGetLayer7Attacks`, and `eurepocGetSummary`.
   - Retain `cisaGetKevSummary` as the authoritative KEV catalog baseline (`catalogVersion`, `dateReleased`, `totalCount`, `knownRansomwareCount`, `topVendors`, `mostRecent`).
   - Classify each failed or empty tool against the four recovery tracks in Step 3.

3. **Step 3 - Targeted Multi-Source Fallback Execution**:
   - **Track A — CISA Advisories (`JAXP00010003` fallback)**:
     - Bypass the failing Java JAXP wrapper by retrieving the live CISA Advisories XML feed (`https://www.cisa.gov/cybersecurity-advisories/all.xml`) using an external streaming/non-JAXP XML parser or verified public advisory lookup.
     - Cross-correlate recent KEV addition notices, ICS advisories (`ICSA-*`), and medical advisories (`ICSMA-*`) against the `cisaGetKevSummary` `dateReleased` timestamp to identify whether any new federal advisories posted within the current reporting window.
   - **Track B — Outages & DDoS (`nadia.prop.cloudflare.radar.apiToken` missing fallback)**:
     - Pivot to the **IODA v2 Outage API** (`BGP` prefix visibility and active-probing telemetry) alongside public **Cloudflare Radar** and **NetBlocks** status reporting and hyperscaler/CDN health checks (AWS, Azure, GCP, Cloudflare).
     - Quantify active vs. recovered country-level BGP drops (exact UTC timestamp, observed vs. baseline prefix counts, percentage drop, and recovery status).
     - Apply **artifact filtering**: explicitly separate and filter out isolated `merit-nt` network-telescope dips that have no corroborating BGP routing or active-probing drop so false positives are not escalated as outages.
   - **Track C — Cyber Incidents (`eurepocGetSummary` empty fallback)**:
     - Correlate verified public OSINT disclosures and EuRepoC public incident tracking covering active ransomware extortion claims, state-targeted/AI-assisted intrusions, supply-chain/web-skimmer compromises, and major institutional outages.
   - **Track D — Watchlist-Free Vulnerability Prioritization**:
     - Structure KEV alerts into actionable tables: *Priority 0 (Known Ransomware & Due Today)*, *Priority 1 (Newly Overdue & Upcoming Deadlines)*, and *Non-KEV Critical Watch* (unpatched critical advisories and active zero-days pending KEV inclusion).

4. **Step 4 - Transparent Provenance Compilation & Archival**:
   - Compile the BLUF markdown briefing containing all four required sections:
     1. *Critical / CISA KEV Alerts*
     2. *CISA Advisories*
     3. *Internet Outages & DDoS Telemetry*
     4. *Notable Cyber Incidents*
   - Include a concise source-provenance note in the header explicitly documenting which native tools degraded (`JAXP00010003`, missing `nadia.prop.cloudflare.radar.apiToken`, empty EuRepoC summary) and which live fallback feeds were correlated.
   - In *Recommended Next Actions*, include both operational security remediations and platform hygiene reminders (configuring `nadia.prop.cloudflare.radar.apiToken` in Settings -> Properties and registering monitored vendors in RAG memory).
   - Archive the completed briefing via `storeBriefEntry` with:
     - `category`: `"security"`
     - `staffName`: `"Cybersecurity Analyst"`
     - `code`: `"cyber_threat_briefing"`
     - `text`: full Markdown briefing
   - Persist a concise run summary and key threat highlights via `saveMemory` so subsequent briefings maintain continuity.

5. **Step 5 - Validation**:
   - Confirm `storeBriefEntry` returns a valid Brief ID and `saveMemory` returns a saved memory UUID.
   - Verify all four required sections are populated with dated, quantified, and source-attributed telemetry rather than empty error placeholders.
   - Verify no uncorroborated `merit-nt` telescope-only anomalies were reported as confirmed Internet outages.

---

## 3. Tool & Command Reference

| Tool / Source | Role in Workflow | Key Arguments / Failure Handling |
| :--- | :--- | :--- |
| `getCurrentDateTime` | Establishes briefing timestamp and BOD due/overdue cutoffs | No arguments required. |
| `searchMemory` | Checks for monitored vendor/tech-stack watchlist | `query: "monitored vendors tech stack security watchlist"`. If `count: 0`, apply global P0/P1 triage. |
| `cisaGetKevSummary` | Primary structured KEV catalog snapshot | Provides `catalogVersion`, `totalCount`, `knownRansomwareCount`, and `mostRecent` entries. |
| `cisaGetAdvisories` | Primary federal advisory feed | Fails with `JAXP00010003` when CISA `all.xml` exceeds 100,000 entity chars -> fall back to live CISA `all.xml` via non-JAXP parsing/OSINT correlation. |
| `cloudflareRadarGetOutages` | Primary global outage feed | Fails when `nadia.prop.cloudflare.radar.apiToken` is unset -> fall back to IODA v2 BGP/active-probing API + public NetBlocks/Cloudflare Radar telemetry. |
| `cloudflareRadarGetLayer7Attacks` | Primary Layer 7 / DDoS anomaly feed | Fails when `nadia.prop.cloudflare.radar.apiToken` is unset -> fall back to public Cloudflare Radar / OSINT DDoS & bot-traffic baseline reporting. |
| `eurepocGetSummary` | Primary structured cyber incident feed | If 0 records returned -> fall back to verified OSINT and public EuRepoC incident reporting. |
| `storeBriefEntry` | Archives final briefing in Nadia Briefs | `category: "security"`, `staffName: "Cybersecurity Analyst"`, `code: "cyber_threat_briefing"`, `text: <markdown>`. |
| `saveMemory` | Logs briefing highlights for cross-day continuity | Store briefing date, key P0 CVEs/incidents, and integration degradation notes. |

---

## 4. Edge Cases & Guardrails

- **Never fabricate telemetry to mask tool errors**: Always disclose exact tool failures (JAXP entity limit, unconfigured `nadia.prop.cloudflare.radar.apiToken`, zero EuRepoC records) in the briefing header's `Sources` line so consumers know the provenance of every figure.
- **Filter single-signal IODA telescope noise**: Do not report `merit-nt` darknet/network-telescope dips as confirmed regional Internet outages unless corroborated by BGP prefix visibility drops or active probing; note them explicitly as filtered artifacts when present.
- **Avoid holiday/weekend false-negative assumptions**: Quiet federal advisory feeds or carrier change freezes do not imply low risk—always check prior-week KEV deadlines rolling overdue during holiday windows and flag active automated exploitation (e.g., Known Ransomware Campaign Use).
- **Preserve actionable due-date math**: Compute `DUE TODAY`, `OVERDUE`, and upcoming 7-day deadlines strictly against the date returned by `getCurrentDateTime`, never relative guesswork.
- **Do not hardcode API keys or bypass configuration**: If `nadia.prop.cloudflare.radar.apiToken` is missing, never ask the user to paste secrets into chat or hardcode tokens in files; instruct them to set `nadia.prop.cloudflare.radar.apiToken` via Settings -> Properties (`~/.nadia/nadia.properties`).
