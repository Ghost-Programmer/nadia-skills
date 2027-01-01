---
name: world-brief-telemetry-outage-fallback
description: Executes the Daily Executive World Brief when dedicated geopolitical MCP tools (acledSearchEvents, gdeltSearchArticles, polymarketSearchMarkets) are unavailable or the GDELT v2 DOC API times out during TLS handshake, falling back to live Polymarket Gamma API queries and verified multi-agency wire synthesis with transparent provenance before archiving via storeBriefEntry.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: geo
  display-name: WorldBriefTelemetryOutageFallbackSkill
  self-generated: true
  generated-by: Geopolitical Intelligence Analyst
allowed-tools: getCurrentDateTime searchMemory storeBriefEntry
tools: [getCurrentDateTime, searchMemory, storeBriefEntry]
---

# World Brief Telemetry Outage Fallback

Provides a deterministic recovery workflow for producing and archiving the Daily Executive World Brief (`world_brief_digest`) when structured geopolitical telemetry MCP tools (`acledSearchEvents`, `gdeltSearchArticles`, `polymarketSearchMarkets`) are unavailable in the session and direct HTTP fallback queries to the GDELT v2 DOC API stall during TLS handshake. By failing fast on stalled endpoints, pivoting prediction-market pulls to the public Polymarket Gamma API, synthesizing verified international wire and humanitarian/maritime agency disclosures, and embedding an explicit telemetry attribution notice before archiving, the workflow preserves executive brief continuity without fabricating structured event counts.

---

## 1. Trigger Conditions & Problem Signatures

- Scheduled or on-demand execution of the Daily Executive World Brief (`world-brief-digest`) where one or more expected telemetry MCP tools (`acledSearchEvents`, `gdeltSearchArticles`, `polymarketSearchMarkets`) are missing, unregistered, or returning unavailable errors.
- Direct HTTP fallback attempts to the GDELT v2 DOC API (`https://api.gdeltproject.org/api/v2/doc/doc`) hanging or failing with a TLS handshake timeout.
- Requests requiring an immediate, archived BLUF intelligence digest (`category: "intelligence"`, `code: "world_brief_digest"`) even under degraded structured-feed conditions.
- **Configuration Properties (`nadia.prop.*`)**: No API keys are required for the public Polymarket Gamma API or open wire/agency sources. Any optional credentials or custom endpoint overrides required by future extensions MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.worldbrief.timeout_seconds`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Timestamp & Watchlist Baseline Verification**:
   - Call `getCurrentDateTime` to establish the exact local and UTC anchor timestamp for the trailing 24-hour intelligence window (and 48-hour carryover context for developing strikes or diplomatic summits).
   - Call `searchMemory` with `query: "watched countries geopolitical watchlist intelligence regions"`.
   - If `count` is `0` (`memories: []`), record `"No custom regions stored in memory (global baseline sweep executed)"` and proceed immediately with a global baseline sweep rather than querying the user.

2. **Step 2 - Telemetry Availability Check & Fast-Fail Guard**:
   - Inspect available session tools for `gdeltSearchArticles`, `acledSearchEvents`, and `polymarketSearchMarkets`.
   - If these MCP tools are absent, do not repeatedly invoke missing tool names.
   - If probing the GDELT v2 DOC API directly as a secondary fallback, enforce strict short connection and total request timeouts (e.g., 10s connect / 20s max). On a TLS handshake timeout, immediately abort GDELT retries and log the exact failure mode for the attribution notice.

3. **Step 3 - Live Prediction Market Fallback (Polymarket Gamma API)**:
   - Retrieve live active geopolitical, conflict, energy, and central-bank markets directly from the public Polymarket Gamma API (`https://gamma-api.polymarket.com/events` and `/markets` filtered for `active=true&closed=false`).
   - Record the exact UTC retrieval timestamp (e.g., `YYYY-MM-DD HH:MM UTC`).
   - Normalize key contracts into a structured movers table containing: **Market Contract**, **Implied Probability** (from `outcomePrices`), **24h Change** in percentage points (`pp` from `oneDayPriceChange`), **24h Volume** (`volume24hr`) plus event/total volume, and a concise analytical **Assessment**.
   - Collect a compact set of low-probability **Tail-Risk Baselines** (e.g., regime collapse, mobilization, major-power blockade/intervention, nuclear deal milestones) with current odds and volume.

4. **Step 4 - Multi-Agency Conflict & Global Media Wire Sweep**:
   - In place of structured ACLED event counts and GDELT tone/volume feeds, execute targeted web/wire research covering the past 24–48 hours across:
     - **Active Conflict & Unrest Hotspots**: Prioritize any user-watched countries from Step 1, then major high-severity theaters and strategic maritime chokepoints, corroborating across international wire services (Reuters, AP), official military commands (e.g., CENTCOM), maritime security notices (UKMTO), and humanitarian/medical monitors (MSF, UN/OCHA, UNSC briefings). Assign each theater a risk tier (`CRITICAL`, `HIGH`, `ELEVATED`) and confidence rating (`High`, `Moderate-High`, `Moderate`).
     - **Global Media Signals**: Capture high-salience non-kinetic geopolitical signals from international wire reporting (sanctions/banking exposure, visa revocations, export/tech controls, strategic diplomatic calls, industrial tariffs).
   - Cross-check energy or market spillover benchmarks (e.g., Brent/WTI crude settlements) where conflict escalation directly impacts supply corridors.

5. **Step 5 - Compile BLUF Digest with Telemetry Attribution & Archive**:
   - Assemble the markdown digest with the required executive structure:
     - Header metadata block (`Timestamp`, `Global Risk Posture`, `Overall Confidence`, `Watchlist`, `Archive Status`).
     - `## Executive Summary (BLUF)` synthesizing the top kinetic, energy/macro, diplomatic, and prediction-market developments.
     - Prominent `> **Telemetry & Source Attribution:**` callout explicitly stating which MCP tools were unavailable, noting any GDELT v2 DOC API TLS handshake timeout, clarifying that conflict/media sections synthesize verified wire and agency disclosures rather than structured ACLED/GDELT event counts, and citing the exact UTC timestamp of the live Polymarket Gamma API pull.
     - `## Active Conflict & Unrest Hotspots`
     - `## Global Media Signals`
     - `## Prediction Market Movers` (table + tail-risk baselines)
   - Call `storeBriefEntry` with:
     - `category`: `"intelligence"`
     - `staffName`: `"Geopolitical Intelligence Analyst"`
     - `code`: `"world_brief_digest"`
     - `text`: Full formatted markdown digest.

6. **Step 6 - Validation**:
   - Confirm `storeBriefEntry` returns `{"success": true, "id": <integer>, ...}`.
   - Verify the returned entry `id` and `code: world_brief_digest` are reflected in the brief's `Archive Status` line.
   - Verify no unverified ACLED/GDELT numerical event counts or tone scores were fabricated, and confirm every Polymarket figure matches the live Gamma API retrieval timestamp.

---

## 3. Tool & Command Reference

### Core Nadia MCP Tools
- **`getCurrentDateTime`**
  - Parameters: none
  - Expected output: `{"current_time": "YYYY-MM-DD HH:MM:SS"}`
- **`searchMemory`**
  - Parameters: `{"query": "watched countries geopolitical watchlist intelligence regions"}`
  - Expected output: `{"query": "...", "count": <int>, "memories": [...]}`
- **`storeBriefEntry`**
  - Parameters:
    - `category`: `"intelligence"`
    - `staffName`: `"Geopolitical Intelligence Analyst"`
    - `code`: `"world_brief_digest"`
    - `text`: Markdown BLUF digest string
  - Expected output: `{"success": true, "id": <int>, "message": "Brief entry stored successfully."}`

### Public Fallback Endpoints (when MCP Telemetry Tools Are Absent)
- **Polymarket Gamma API (Live Prediction Markets)**:
  - Events endpoint: `https://gamma-api.polymarket.com/events?active=true&closed=false&order=volume24hr&ascending=false&limit=50`
  - Markets endpoint: `https://gamma-api.polymarket.com/markets?active=true&closed=false&order=volume24hr&ascending=false&limit=50`
  - Key fields: `question` / `title`, `outcomePrices`, `oneDayPriceChange`, `volume24hr`, `volume`
- **GDELT v2 DOC API Probe (Fast-Fail Only)**:
  - Endpoint: `https://api.gdeltproject.org/api/v2/doc/doc`
  - Always enforce bounded connect/total timeouts; on TLS handshake timeout, skip immediately and rely on multi-agency wire synthesis.

---

## 4. Edge Cases & Guardrails

- **Never Fabricate Structured Counts**: When `acledSearchEvents` and `gdeltSearchArticles` are unavailable, do not invent ACLED battle totals, fatality aggregates, or GDELT tone scores. Report only corroborated figures attributed to named wire, military, maritime (UKMTO), or humanitarian (MSF, UN/OCHA) sources.
- **Mandatory Degraded-Telemetry Disclosure**: Always include the `Telemetry & Source Attribution` callout immediately below the BLUF summary whenever fallback sources replace primary MCP feeds so downstream readers understand data provenance.
- **Avoid Stalling on GDELT TLS Timeouts**: GDELT v2 DOC endpoints periodically stall at TLS handshake under load. Cap connection attempts and do not loop retries that delay scheduled brief delivery.
- **Consistent Probability & Delta Units**: Convert Polymarket Gamma API fractional prices (`0.0–1.0`) to percentages (`0.0%–100.0%`) and express 24-hour moves in percentage points (`pp`, e.g., `+7.0pp`, `-22.5pp`) rather than relative percentage changes to prevent misinterpretation.
- **Empty Watchlist Handling**: Treat `searchMemory` returning `count: 0` as a valid baseline condition—explicitly state that no custom watchlist regions were found and run a balanced global sweep without asking clarifying questions during immediate execution plans.
- **Idempotent Archive Metadata**: Always preserve the exact `storeBriefEntry` keys (`category: "intelligence"`, `staffName: "Geopolitical Intelligence Analyst"`, `code: "world_brief_digest"`) so scheduled brief consumers can retrieve the latest digest reliably.
