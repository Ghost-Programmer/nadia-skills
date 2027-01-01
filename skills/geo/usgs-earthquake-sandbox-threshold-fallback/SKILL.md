---
name: usgs-earthquake-sandbox-threshold-fallback
description: Produces a verified multi-window global seismic hazard situation report using tiered trackGlobalEarthquakes threshold-differencing and NASA EONET corroboration when the execution sandbox lacks Python/curl/wget for raw USGS GeoJSON parsing and secondary feeds (ReliefWeb, GDELT) are unavailable.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: geo
  display-name: UsgsEarthquakeSandboxThresholdFallbackSkill
  self-generated: true
  generated-by: Crisis & Hazard Monitor
allowed-tools: getCurrentDateTime getSkillInstructions searchMemory showMap trackGlobalEarthquakes eonetSearchNaturalEvents reliefwebSearchDisasters listMapPins executeSessionCommand gdeltSearchGeoEvents getEarthquakeTrackingStatus getBriefEntries
tools: [getCurrentDateTime, getSkillInstructions, searchMemory, showMap, trackGlobalEarthquakes, eonetSearchNaturalEvents, reliefwebSearchDisasters, listMapPins, executeSessionCommand, gdeltSearchGeoEvents, getEarthquakeTrackingStatus, getBriefEntries]
---

# USGS Earthquake Sandbox & Feed Degradation Threshold-Differencing Fallback

When performing a global seismic hazard assessment (`earthquakes-hazards`), raw USGS GeoJSON scripts (e.g. `usgs_hazards.py`) can fail inside restricted execution sandboxes (such as read-only `alpine:3.20` containers lacking `python`, `curl`, and outbound `wget`), while secondary corroboration feeds (`reliefwebSearchDisasters`, `gdeltSearchGeoEvents`) may simultaneously fail due to unconfigured app names or upstream HTTP 404 errors. This skill provides a bounded, reproducible fallback workflow that reconstructs accurate 24-hour, 7-day, and 30-day magnitude histograms via tiered `trackGlobalEarthquakes` threshold-differencing, preserves map state, corroborates with NASA EONET, and stays safely under the 25-call per-turn tool limit.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill when the user requests a recent earthquake check or seismic hazard severity summary and one or more of the following degradation signatures occur:

- `executeSessionCommand` fails to run `usgs_hazards.py` or fetch raw USGS GeoJSON because the container is read-only or lacks `python`, `curl`, or network-enabled `wget`.
- `trackGlobalEarthquakes` succeeds but only returns aggregate fields (`earthquakes_found`, `min_magnitude`, `lookback_hours`, `max_magnitude`, `strongest_event`) without per-event depth, exact coordinates, exact UTC timestamps, PAGER levels, or tsunami flags.
- `reliefwebSearchDisasters` returns a configuration error indicating `nadia.prop.reliefweb.appname` is missing.
- `gdeltSearchGeoEvents` returns an upstream HTTP `404` or empty error response.
- **Configuration Properties (`nadia.prop.*`)**: This fallback operates without extra credentials. To restore optional UN OCHA ReliefWeb humanitarian disaster cross-checks in future runs, `nadia.prop.reliefweb.appname` must be configured in `~/.nadia/nadia.properties` (via `setNadiaProperty` or the Settings View **Properties** tab).

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Context & Watchlist Verification (2–3 tool calls)**
   - Call `getCurrentDateTime` to anchor the SitRep timestamp and lookback windows.
   - Call `searchMemory` for `"home location watched regions earthquake alert thresholds"` to determine whether localized `M2.5+` screening or regional escalation applies.
   - Call `showMap` to open the World Map Viewer so seismic overlays render for the user.

2. **Step 2 - Sandbox & Secondary Feed Short-Circuit Check**
   - If you verify raw USGS GeoJSON access via `executeSessionCommand` and encounter missing `python`/`curl` or blocked `wget` in a minimal read-only container, **immediately abort further shell retries** (do not spend more than 1 probe call).
   - If `reliefwebSearchDisasters` reports missing `nadia.prop.reliefweb.appname` or `gdeltSearchGeoEvents` returns HTTP `404`, **do not retry**; log the feed status and rely on `eonetSearchNaturalEvents` for multi-hazard corroboration.

3. **Step 3 - Tiered `trackGlobalEarthquakes` Threshold-Differencing (6–10 tool calls)**
   - Execute `trackGlobalEarthquakes` across three lookback horizons (`720` hours = 30d, `24` hours = 1d, and `168` hours = 7d) using progressively lower `min_magnitude` thresholds to reconstruct exact magnitude-band counts by subtraction:
     - **30-Day Context (`lookback_hours=720`)**:
       1. Query `min_magnitude=6.0` (captures total `M6.0+`, `max_magnitude`, and `strongest_event`).
       2. If `earthquakes_found > 0`, query `min_magnitude=6.5` to split `M6.0–6.4 = count(6.0+) - count(6.5+)` and `M6.5+ = count(6.5+)`.
     - **7-Day Baseline (`lookback_hours=168`)**:
       1. Query `min_magnitude=6.0`. If `0`, immediately deduce `M6.0–6.4 = 0`, `M6.5+ = 0`, and 24-hour `M6.0+ = 0` (skipping redundant higher-threshold calls).
       2. Query `min_magnitude=5.5`, then `min_magnitude=5.0`.
       3. Defer the broadest `min_magnitude=4.5, lookback_hours=168` query until **last** in the `trackGlobalEarthquakes` sequence so the World Map Viewer finishes populated with the full 7-day `M4.5+` global epicenters rather than a narrow threshold subset.
     - **24-Hour Immediate Window (`lookback_hours=24`)**:
       1. Query `min_magnitude=5.0` and `min_magnitude=4.5` (and `6.0` only if 7-day `M6.0+ > 0`) to compute `M4.5–4.9 = count(4.5+) - count(5.0+)` and isolate active 24h peak events.
   - **Truncation Check**: If any `trackGlobalEarthquakes` call returns an exact default cap (e.g. `earthquakes_found: 50` on a 7-day `M4.5+` query), re-query with a higher result limit before computing band differences so the lower-magnitude bucket is not undercounted.
   - Compute mutually exclusive bands strictly via subtraction:
     - `M4.5–4.9 = count(M>=4.5) - count(M>=5.0)`
     - `M5.0–5.4 = count(M>=5.0) - count(M>=5.5)`
     - `M5.5–5.9 = count(M>=5.5) - count(M>=6.0)`
     - `M6.0–6.4 = count(M>=6.0) - count(M>=6.5)`

4. **Step 4 - Multi-Hazard Corroboration & Operational State (2–3 tool calls)**
   - Call `eonetSearchNaturalEvents` for open earthquake events over the past 7 and/or 30 days to cross-check NASA EONET hazard alerts without requiring API keys.
   - Optionally call `getEarthquakeTrackingStatus` and `getBriefEntries` (or `listMapPins`) while remaining well below the 25-call per-turn budget.

5. **Step 5 - Validation & Structured Situation Report**
   - Verify mathematical consistency across every row of the breakdown table (band sums must equal the total for that lookback window, and `24h count <= 7d count <= 30d count` for every threshold).
   - Assign hazard severity and escalation status:
     - **Immediate (24h–7d)**: `0` events `M >= 6.0` with peak in `M5.5–5.9` classifies as **MODERATE** global severity (no high-priority escalation unless a saved watched region is impacted).
     - **30-Day Context**: Presence of prior `M >= 6.0` / `M >= 7.0` events classifies as **ELEVATED / HIGH residual aftershock risk** for the affected tectonic arc.
   - Present the Strongest Verified Seismic Events table with `*Unavailable*` explicitly marked for per-event fields not returned by aggregate queries (`Depth`, `Coordinates`, `Exact UTC Time`, `Tsunami Alert`), accompanied by an explicit Operational Notes section documenting sandbox/feed limitations and concrete recovery actions.

---

## 3. Tool & Command Reference

- `getCurrentDateTime`: Anchors the SitRep timestamp and lookback window boundaries.
- `searchMemory`: Checks saved home location, watched seismic regions, and custom alert thresholds.
- `showMap`: Opens the World Map Viewer window prior to plotting epicenters.
- `trackGlobalEarthquakes`: Primary seismic telemetry and map-plotting tool.
  - Key parameters: `min_magnitude` (`4.5`, `5.0`, `5.5`, `6.0`, `6.5`), `lookback_hours` (`24`, `168`, `720`), and explicit high result limit when querying dense bands (`M4.5+` over `168h`) to prevent `50`-event truncation.
  - Returns aggregate telemetry: `earthquakes_found`, `max_magnitude`, `strongest_event`.
- `eonetSearchNaturalEvents`: Zero-credential secondary check for open NASA EONET earthquake/natural hazard alerts when ReliefWeb and GDELT are unavailable.
- `getEarthquakeTrackingStatus` / `getBriefEntries` / `listMapPins`: Optional operational checks to inspect active background tracking, prior hazard briefs, and existing map pins.
- `reliefwebSearchDisasters` / `gdeltSearchGeoEvents`: Optional humanitarian/geopolitical corroboration; short-circuit immediately on missing `nadia.prop.reliefweb.appname` or HTTP `404`.

---

## 4. Edge Cases & Guardrails

- **Tool Call Budget (25-Call Per-Turn Limit)**: Budget ~12–16 total tool calls by pruning zero-count branches (e.g., if 7-day `M6.0+ == 0`, skip 7-day `M6.5+` and 24-hour `M6.0+`) and never retrying failed sandbox `python`/`curl`/`wget` or 404/unconfigured API calls. This preserves headroom for tracking status checks and Brief archiving.
- **Default Result Cap Truncation**: `trackGlobalEarthquakes` may default to `50` returned events. Always verify whether `earthquakes_found` hits a round cap (`50`) on `M4.5+` 7-day queries and increase the limit before subtracting magnitude buckets; otherwise `M4.5–4.9` counts will be severely understated.
- **Map Layer Preservation**: Always make `trackGlobalEarthquakes(min_magnitude=4.5, lookback_hours=168)` your **final** earthquake-tracking call so the World Map Viewer retains the complete 7-day `M4.5+` global view instead of being overwritten by a sparse `M6.5+` or `24h` slice.
- **No Fabricated Per-Event Metadata**: Aggregate `trackGlobalEarthquakes` outputs do not expose focal depth, exact latitude/longitude, exact UTC timestamps, PAGER alert levels, or tsunami advisories. Always mark unavailable columns as `*Unavailable*` with a clear footnote rather than guessing.
- **Monotonicity Sanity Check**: Because USGS feeds update continuously, if a later broad query returns a newly occurred event causing a negative or inconsistent difference against an earlier narrow query, re-check the affected narrow threshold or note live feed drift in Operational Notes.
