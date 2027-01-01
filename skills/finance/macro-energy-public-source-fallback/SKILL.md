---
name: macro-energy-public-source-fallback
description: Recovers and archives the Macro & Energy Morning Pulse via a single batched primary public-source fetch (NY Fed, U.S. Treasury, BLS, EIA WNGSR, Yahoo Finance futures, Polymarket Gamma API) when dedicated FRED/EIA/GIE/Polymarket MCP tools are unbound, FRED CSV endpoints time out, or API keys are unset. Trigger this skill to avoid exhausting the per-turn tool-call cap during macro/energy telemetry pulls.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: finance
  display-name: MacroEnergyPublicSourceFallbackSkill
  self-generated: true
  generated-by: Macro & Energy Economist
allowed-tools: getCurrentDateTime searchMemory getSkillInstructions getBriefEntries executeSessionCommand calculateExpression storeBriefEntry
tools: [getCurrentDateTime, searchMemory, getSkillInstructions, getBriefEntries, executeSessionCommand, calculateExpression, storeBriefEntry]
---

# Macro & Energy Public-Source Fallback Pulse

When executing a Macro & Energy Morning Pulse, dedicated MCP tools (`fredGetSeries`, `eiaGetEnergySeries`, `gieGetEuGasStorage`, `polymarketSearchMarkets`) may be unbound or inactive, FRED CSV endpoints may time out, and `FRED_API_KEY` / `EIA_API_KEY` / `GIE_API_KEY` may be unset. Probing alternative endpoints one shell command at a time quickly exhausts the per-turn tool execution cap (25 calls) and prevents `storeBriefEntry` from committing. This skill codifies a reproducible, low-tool-count workflow that pulls all authoritative primary public sources in a single batched `executeSessionCommand` call, computes spreads with `calculateExpression`, transparently flags key-gated gaps, and reliably commits the brief.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill whenever one or more of the following occur during a macro/energy pulse or market brief:
- `getSkillInstructions` returns `Active skill not found: macro-economics` or `Active skill not found: energy-shock-assessment`.
- Dedicated MCP tools (`fredGetSeries`, `eiaGetEnergySeries`, `gieGetEuGasStorage`, `polymarketSearchMarkets`) are absent from the active toolset.
- Direct FRED CSV downloads (`fred.stlouisfed.org/graph/fredgraph.csv`) time out and `FRED_API_KEY` is unset.
- `eia.gov` / `ir.eia.gov/wpsr` returns `HTTP 403` and `EIA_API_KEY` is unset.
- `agsi.gie.eu/api` rejects requests requiring an `x-key` header and `GIE_API_KEY` is unset.
- **Configuration Properties (`nadia.prop.*`)**: This fallback workflow runs with zero credentials using public primary sources. To restore automated key-gated feeds (EIA WPSR crude oil inventories, GIE AGSI+ EU gas storage fill levels, and authenticated FRED API access), any settings, API keys, or credentials required by those feeds MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.fred.apiKey`, `nadia.prop.eia.apiKey`, `nadia.prop.gie.apiKey`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification (Parallel, <= 3 Tool Calls)**:
   - Call `getCurrentDateTime`, `searchMemory` (query: `"macro watchlist fred series energy benchmarks"`), and `getBriefEntries` in parallel to establish the current date/year, any user watchlist overrides, and prior brief state.
   - Do **not** spend repeated turns probing unbound MCP tools or retrying timed-out FRED CSV endpoints. Immediately transition to Step 2.

2. **Step 2 - Batched Primary Public Telemetry Pull (Single `executeSessionCommand` Call)**:
   - Execute **one** self-contained Python script via `executeSessionCommand` (with a strict `10s` per-request timeout and isolated `try/except` blocks per source) that retrieves and prints structured JSON for all six public primary feeds:
     1. **Effective Fed Funds Rate (`FEDFUNDS` primary source)**: Fetch NY Fed Markets API `https://markets.newyorkfed.org/api/rates/unsecured/effr/last/5.json` for latest `EFFR`, target range (`targetRateFrom`/`targetRateTo`), and prior-week comparison.
     2. **U.S. Treasury Par Yield Curve (`DGS10`, `DGS2`, `3 Mo`, `30 Yr`)**: Fetch U.S. Treasury CSV `https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{YYYY}/all?type=daily_treasury_yield_curve&field_tdr_date_value={YYYY}&page&_format=csv` (using the current year from Step 1; fall back to `{YYYY-1}` in early January) and extract the latest row, prior trading day, and 1-week-ago row.
     3. **U.S. Headline CPI & Unemployment (`CPIAUCSL`, `UNRATE`)**: `POST` to BLS Public Data API v1 `https://api.bls.gov/publicAPI/v1/timeseries/data/` with JSON body `{"seriesid": ["CUSR0000SA0", "LNS14000000"], "startyear": "<YYYY-1>", "endyear": "<YYYY>"}` and extract latest month, prior month, and year-ago observations.
     4. **Energy Futures Benchmarks (WTI, Brent, Henry Hub, Dutch TTF)**: Fetch Yahoo Finance chart API `https://query1.finance.yahoo.com/v8/finance/chart/{SYMBOL}?range=5d&interval=1d` with a standard browser `User-Agent` header for `CL=F`, `BZ=F`, `NG=F`, and `TTF=F`; extract latest price, previous close, and observation dates.
     5. **U.S. Working Gas Storage (Lower 48)**: Fetch EIA Form EIA-912 public Weekly Natural Gas Storage Report (`https://ir.eia.gov/ngs/wngsr.txt` or `https://ir.eia.gov/ngs/ngs.html`) to extract current Lower 48 total (Bcf), week-over-week change, YoY delta, 5-year average delta, report week-ending date, and next release schedule.
     6. **Market-Implied Macro Odds (Fed & Recession)**: Query Polymarket Gamma API (`https://gamma-api.polymarket.com/events?active=true&closed=false&limit=100` and/or `/public-search?q=Fed` and `/public-search?q=recession`) to extract active FOMC decision markets, annual rate hike/cut count markets, and U.S./major-economy recession markets with volume and implied probabilities.
   - Check in the same script whether `EIA_API_KEY` or `GIE_API_KEY` are present; only query EIA WPSR API v2 or `agsi.gie.eu/api` (`x-key` header) if their respective keys are configured. Otherwise emit an explicit `unavailable` status with reason rather than retrying HTTP 403/401 endpoints.

3. **Step 3 - Derived Spreads & Delta Verification**:
   - Call `calculateExpression` to compute and verify all derived metrics (avoiding mental arithmetic):
     - **10Y–2Y Treasury Spread** (`DGS10 - DGS2`) and prior-day spread (in `%` and `bps`).
     - **10Y–3M Treasury Spread** (`DGS10 - DGS3MO`) and weekly yield changes in `bps`.
     - **Headline CPI MoM % and YoY %** (`((latest - prior) / prior) * 100`).
     - **Brent–WTI Spread** (`BZ=F - CL=F`) and daily `%` changes for `CL=F`, `BZ=F`, `NG=F`, and `TTF=F`.

4. **Step 4 - Assemble & Commit the Pulse**:
   - Format the pulse into four concise Markdown sections:
     1. **Rates, Yields & Inflation** (Series/Primary Source, Latest Value, Observation Date, Delta/Spread).
     2. **Energy Benchmarks & Storage** (including `*Unavailable*` rows for EIA `WPSR` / GIE `AGSI+` when keys are unset).
     3. **Market-Implied Macro Odds (Polymarket)** (Market, Volume, Implied Probabilities).
     4. **Key Takeaways & Telemetry Notes** (Energy Shock Regime classification, Macro Regime summary, and explicit disclosure of fallback sources and missing keys).
   - Call `storeBriefEntry` with:
     - `category`: `"macro"`
     - `staffName`: `"Macro & Energy Economist"`
     - `code`: `"macro_energy_pulse"`
     - `text`: Complete formatted Markdown pulse.

5. **Step 5 - Validation**:
   - Verify `storeBriefEntry` succeeded well within the 25-tool-call per-turn budget (target: **6–10 total tool calls** across the entire workflow).
   - Confirm every reported figure includes an explicit observation date and unit (`%`, `bps`, `USD/bbl`, `USD/MMBtu`, `EUR/MWh`, `Bcf`).
   - Confirm no unavailable feed (`WPSR` crude inventories, `AGSI+` EU gas fill level) was fabricated or silently omitted.

---

## 3. Tool & Command Reference

### Primary Public Fallback Mapping

| Missing Tool / Series | Authoritative Public Fallback Source | Endpoint / Series Identifier | Auth Required |
| :--- | :--- | :--- | :--- |
| `fredGetSeries` (`FEDFUNDS`) | NY Fed Markets Data API (`EFFR`) | `https://markets.newyorkfed.org/api/rates/unsecured/effr/last/5.json` | None |
| `fredGetSeries` (`DGS10`, `DGS2`, `DGS3MO`, `DGS30`) | U.S. Treasury Daily Par Yield Curve CSV | `https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{YYYY}/all?type=daily_treasury_yield_curve&field_tdr_date_value={YYYY}&page&_format=csv` | None |
| `fredGetSeries` (`CPIAUCSL`, `UNRATE`) | BLS Public Data API v1 | `POST https://api.bls.gov/publicAPI/v1/timeseries/data/` (`CUSR0000SA0`, `LNS14000000`) | None (v1) |
| `eiaGetEnergySeries` (Crude / NatGas Prices) | Yahoo Finance Futures Chart API | `https://query1.finance.yahoo.com/v8/finance/chart/{CL=F,BZ=F,NG=F,TTF=F}?range=5d&interval=1d` | None (`User-Agent` header) |
| `eiaGetEnergySeries` (U.S. Gas Storage) | EIA Form EIA-912 (`WNGSR`) | `https://ir.eia.gov/ngs/wngsr.txt` (fallback: `https://ir.eia.gov/ngs/ngs.html`) | None |
| `eiaGetEnergySeries` (U.S. Crude Inventories) | EIA API v2 (`WPSR`) | `ir.eia.gov/wpsr` returns HTTP 403; use EIA API v2 only when key is configured | `EIA_API_KEY` |
| `gieGetEuGasStorage` (EU Gas Storage Fill) | GIE `AGSI+` API | `https://agsi.gie.eu/api` (`x-key` header) | `GIE_API_KEY` |
| `polymarketSearchMarkets` | Polymarket Gamma API | `https://gamma-api.polymarket.com/events?active=true&closed=false&limit=100` | None |

### Executed Platform Tools

- `getCurrentDateTime`: Establishes timestamp and current year (`YYYY`) for Treasury CSV and BLS `startyear`/`endyear`.
- `searchMemory`: Checks saved watchlists or custom benchmark overrides.
- `getBriefEntries`: Checks prior archived pulses for continuity.
- `executeSessionCommand`: Runs the single batched Python/HTTP telemetry script (minimize to 1–2 invocations total).
- `calculateExpression`: Computes yield spreads, CPI MoM/YoY rates, Brent–WTI spread, and daily percentage changes.
- `storeBriefEntry`: Archives the final pulse under `category: "macro"`, `staffName: "Macro & Energy Economist"`, `code: "macro_energy_pulse"`.

---

## 4. Edge Cases & Guardrails

- **Hard Tool-Call Cap Protection (25 Calls/Turn)**: Never run one `executeSessionCommand` per data source or iterate blindly over failed endpoints. Batching all HTTP fetches into a single script keeps total turn usage under 10 calls and guarantees room for `calculateExpression` and `storeBriefEntry`.
- **Fail Fast on Known Blockers**: Do not retry `fred.stlouisfed.org` after a timeout, do not bypass HTTP 403 on `ir.eia.gov/wpsr`, and do not repeatedly query `agsi.gie.eu/api` without `GIE_API_KEY`. Record them cleanly as `*Unavailable*` with the exact HTTP/auth reason in Telemetry Notes.
- **No Unverified Interpolation**: Never estimate or carry forward stale numbers for unavailable crude inventory or EU gas storage series; clearly state what key is needed to restore automated telemetry.
- **Release-Lag & Year-Boundary Handling**:
  - Treasury Par Curve and NY Fed EFFR reflect the most recent U.S. business day (expect 1–3 calendar days lag on Mondays/holidays).
  - BLS `CUSR0000SA0` and `LNS14000000` are monthly releases (~1 month lag); always pair them with the exact `YYYY-MM` period.
  - During the first trading days of January, if the current-year Treasury CSV returns empty or 404, automatically fall back to `{YYYY-1}`.
- **Unit & Sign Hygiene**: Keep Treasury yields in `%`, spreads in both `%` and `bps`, WTI/Brent in `USD/bbl`, Henry Hub in `USD/MMBtu`, Dutch TTF in `EUR/MWh`, and U.S. working gas in `Bcf`. Always verify Polymarket outcome prices sum coherently and report market volume to distinguish liquid benchmarks from thin contracts.
