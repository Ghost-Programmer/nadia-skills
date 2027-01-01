---
name: reliefweb-outage-gdacs-hazard-fallback
description: Recovers global hazard and humanitarian SitRep sweeps when ReliefWeb API v1 (HTTP 410 Gone), API v2 (HTTP 403 unapproved appname), and ReliefWeb RSS (empty payload) fail by failing over to GDACS Global Disaster RSS and deduplicating results with USGS, NASA EONET, and WHO DON feeds before archiving via storeBriefEntry.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: geo
  display-name: ReliefWebOutageGdacsHazardFallbackSkill
  self-generated: true
  generated-by: Crisis & Hazard Monitor
allowed-tools: getCurrentDateTime searchMemory executeSessionCommand getSkillInstructions storeBriefEntry
tools: [getCurrentDateTime, searchMemory, executeSessionCommand, getSkillInstructions, storeBriefEntry]
---

# ReliefWeb Outage & GDACS Global Hazard Sweep Fallback

This skill codifies a resilient multi-source hazard collection and SitRep archiving workflow for scheduled or ad-hoc Global Hazards & Humanitarian Sweeps when ReliefWeb disaster endpoints are unavailable (HTTP 410 on API v1, HTTP 403 on API v2 without an approved `appname`, or empty RSS payloads). It replaces failed ReliefWeb queries with the GDACS Global Disaster RSS feed, deduplicates overlapping alerts across USGS, NASA EONET, and WHO Disease Outbreak News (DON), enforces `M >= 6.0` seismic escalation checks, and archives the resulting SitRep.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill whenever any of the following occur during a global hazard or humanitarian sweep:
- `https://api.reliefweb.int/v1/disasters` fails with **HTTP 410 Gone** (deprecated API v1 endpoint).
- `https://api.reliefweb.int/v2/disasters` fails with **HTTP 403 Forbidden** (unregistered or unapproved `appname` parameter).
- ReliefWeb RSS disaster feeds return an empty XML/payload body.
- A sweep instruction references logical feed actions (`reliefwebSearchDisasters`, `eonetSearchNaturalEvents`, `whoGetOutbreakNews`, `trackGlobalEarthquakes`) that must be executed via `executeSessionCommand` and reconciled into a single `hazard_sitrep` brief entry.
- **Configuration Properties (`nadia.prop.*`)**: No API keys are required for the GDACS, USGS, NASA EONET, or WHO DON fallback feeds. If an approved ReliefWeb API v2 `appname` is later provisioned, store it in `~/.nadia/nadia.properties` as `nadia.prop.reliefweb.appname` and access it via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab before retrying ReliefWeb v2.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification**:
   - Call `getCurrentDateTime` to capture the exact sweep timestamp for local and UTC reporting.
   - Call `searchMemory` with query `"home location watched regions hazard alerts"` to identify any saved home coordinates, watched regions, or localized alert thresholds. Record explicitly if `count` is `0`.
   - Optionally call `getSkillInstructions` for `earthquakes-hazards` or `humanitarian-crisis-tracker` if local helper scripts are referenced by the workspace.

2. **Step 2 - Multi-Feed Collection & ReliefWeb-to-GDACS Failover**:
   - Collect the four hazard domains via `executeSessionCommand` (using Python standard library `urllib.request`, `json`, and `xml.etree.ElementTree` with an explicit `User-Agent` header and 15–20s timeout):
     - **Seismic (USGS)**: Fetch 7-day `M >= 5.0` global earthquakes, extracting `id`, `magnitude`, `place`, `time_utc`, `longitude`, `latitude`, `depth_km`, `tsunami`, `alert` (PAGER level), and event `url`.
     - **Natural Events (NASA EONET)**: Fetch open events (`status=open`), extracting `id`, `title`, `categories`, `date`, `coords`, `mag`, and `unit`. Separate active wildfires, tropical cyclones, volcanoes, and floods from routine prescribed burns (`Prescribed Fire ... RX`).
     - **Public Health (WHO DON)**: Fetch recent Disease Outbreak News items, extracting DON ID (e.g., `2026-DON636`), pathogen/disease, affected country/region, and UTC timestamp.
     - **Humanitarian & Multi-Hazard Disasters (ReliefWeb Triage -> GDACS Fallback)**:
       - Do **not** retry ReliefWeb API v1 (`HTTP 410 Gone`).
       - Only query ReliefWeb API v2 if an approved `nadia.prop.reliefweb.appname` is available; if it returns `HTTP 403 Forbidden` or ReliefWeb RSS returns empty, immediately fail over to **GDACS Global Disaster RSS** (`https://www.gdacs.org/xml/rss.xml`).
       - Aggregate GDACS active alerts by event type (`EQ`, `TC`, `FL`, `VO`, `DR`, `WF`) and alert level (`Red`, `Orange`, `Green`), capturing GDACS event IDs, affected regions/coordinates, and impact metrics (e.g., drought area in km² or population exposed to MMI thresholds).

3. **Step 3 - Cross-Feed Deduplication, Severity Triage & Escalation**:
   - **Deduplicate overlapping alerts**: Match USGS earthquakes with GDACS `EQ` alerts (by UTC timestamp, magnitude, and coordinates) and combine their references (e.g., `USGS us7000u727 / GDACS EQ 1583198`). Similarly group overlapping EONET and GDACS cyclone, flood, and wildfire entries.
   - **Prioritize by severity**:
     - `HIGH`: `M >= 6.0` earthquakes, PAGER Yellow/Orange/Red or tsunami-flagged events, GDACS Red alerts, and high-consequence WHO DON outbreaks (e.g., filoviruses, clade Ia mpox).
     - `ELEVATED` / `ORANGE`: Regional WHO DON outbreaks and GDACS Orange ongoing disasters (e.g., multi-country agricultural droughts).
     - `MODERATE`: `M5.0–M5.9` earthquakes, named tropical cyclones, and active volcanic alerts.
     - `LOW–MODERATE`: GDACS Green flood/wildfire notifications and notable non-prescribed wildfires.
   - **Safety Escalation Check**: Flag any event meeting `M >= 6.0`, active tsunami flag, PAGER Yellow+, or watch-zone proximity in a dedicated **Escalation & Feed Notes** section (noting clearly if direct alerting tools such as Slack are unavailable in the session).

4. **Step 4 - Validation & Archiving**:
   - Confirm that all four domains (seismic, natural events, public health, disaster fallback) produced valid parsed data and that total GDACS fallback counts by hazard code (`WF`, `DR`, `FL`, `EQ`, `TC`) are documented alongside the exact ReliefWeb failure modes.
   - Call `storeBriefEntry` with:
     - `category`: `"hazards"`
     - `staffName`: `"Crisis & Hazard Monitor"`
     - `code`: `"hazard_sitrep"`
     - `text`: Complete Markdown SitRep containing Sweep Timestamp, Watched Regions status, Top Active Hazards table (`Severity | Event | Region / Coordinates | Source & Timestamp (UTC)`), Additional Watchlist, and Escalation & Feed Notes.
   - Verify `storeBriefEntry` returns an archived entry ID and include it in the final SitRep summary.

---

## 3. Tool & Command Reference

### Core Tools
- `getCurrentDateTime`: Retrieves current local timestamp to anchor sweep windows and UTC conversions.
- `searchMemory`: Query `"home location watched regions hazard alerts"` to check for user watch zones.
- `getSkillInstructions`: Optional lookup of companion skill scripts (`earthquakes-hazards`, `humanitarian-crisis-tracker`).
- `executeSessionCommand`: Executes Python feed-collection and XML/JSON parsing commands.
- `storeBriefEntry`: Archives the SitRep with `category: "hazards"`, `staffName: "Crisis & Hazard Monitor"`, `code: "hazard_sitrep"`, and `text: <markdown>`.

### Verified Feed Endpoints & Fallback Command Patterns

**GDACS Global Disaster RSS Fallback (replaces failed ReliefWeb v1/v2/RSS):**
```bash
python -c "import urllib.request, xml.etree.ElementTree as ET, collections; req=urllib.request.Request('https://www.gdacs.org/xml/rss.xml', headers={'User-Agent':'Nadia/1.0'}); root=ET.fromstring(urllib.request.urlopen(req, timeout=20).read()); ns={'gdacs':'http://www.gdacs.org'}; items=root.findall('./channel/item'); counts=collections.Counter(i.findtext('gdacs:eventtype','',ns) for i in items); print('TOTAL:', len(items), dict(counts)); [print(i.findtext('gdacs:alertlevel','',ns), i.findtext('gdacs:eventtype','',ns), i.findtext('gdacs:eventid','',ns), '|', i.findtext('title','')) for i in items if i.findtext('gdacs:alertlevel','',ns) in ('Red','Orange') or i.findtext('gdacs:eventtype','',ns) in ('EQ','TC','FL','DR')][:30]"
```

**USGS Significant Earthquakes (7-day, M >= 5.0):**
```bash
python -c "import urllib.request, json, datetime; start=(datetime.datetime.utcnow()-datetime.timedelta(days=7)).strftime('%Y-%m-%d'); url=f'https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime={start}&minmagnitude=5.0&orderby=time'; d=json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'Nadia/1.0'}), timeout=20).read()); print(json.dumps([{'id':f['id'],'mag':f['properties']['mag'],'place':f['properties']['place'],'time_utc':datetime.datetime.utcfromtimestamp(f['properties']['time']/1000).strftime('%Y-%m-%d %H:%M:%S UTC'),'coords':f['geometry']['coordinates'],'tsunami':bool(f['properties']['tsunami']),'alert':f['properties']['alert'],'url':f['properties']['url']} for f in d['features']], indent=2))"
```

**NASA EONET Open Natural Events (v3):**
```bash
python -c "import urllib.request, json; url='https://eonet.gsfc.nasa.gov/api/v3/events?status=open&limit=50'; d=json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'Nadia/1.0'}), timeout=20).read()); print(json.dumps([{'id':e['id'],'title':e['title'],'categories':[c['title'] for c in e.get('categories',[])],'date':e['geometry'][-1]['date'] if e.get('geometry') else None,'coords':e['geometry'][-1]['coordinates'] if e.get('geometry') else None,'mag':e['geometry'][-1].get('magnitudeValue') if e.get('geometry') else None,'unit':e['geometry'][-1].get('magnitudeUnit') if e.get('geometry') else None} for e in d.get('events',[])], indent=2))"
```

**WHO Disease Outbreak News (DON OData API):**
```bash
python -c "import urllib.request, json; url='https://www.who.int/api/news/diseaseoutbreaknews?$orderby=PublicationDate%20desc&$top=10'; d=json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'Nadia/1.0'}), timeout=20).read()); print(json.dumps([{'don_id':i.get('DonId'),'title':i.get('Title'),'date':i.get('PublicationDate')} for i in d.get('value',[])], indent=2))"
```

---

## 4. Edge Cases & Guardrails

- **Do Not Retry Permanently Deprecated ReliefWeb v1**: Once HTTP `410 Gone` is observed on ReliefWeb API v1 or HTTP `403 Forbidden` on v2 without an approved `appname`, stop retrying ReliefWeb immediately and execute the GDACS RSS fallback to avoid burning sweep latency.
- **Explicit Feed Caveat Reporting**: Always record the exact upstream failure status (e.g., ReliefWeb v1 HTTP 410, v2 HTTP 403, empty RSS) and the GDACS fallback alert breakdown in the SitRep's **Escalation & Feed Notes** section so downstream consumers know disaster coverage came from GDACS rather than ReliefWeb.
- **Prescribed Burns vs. Wildfires**: NASA EONET frequently includes US prescribed fires (`Prescribed Fire ... RX`) alongside active wildfires. Exclude routine prescribed burns from the top active hazard table unless they threaten a configured watch zone.
- **No Fabricated Watch Zones**: When `searchMemory` returns zero matches, never invent default coordinates or regions; state `"None configured in memory"` and note that localized threshold escalation requires saved locations.
- **Escalation Without Push Channels**: If an `M >= 6.0` earthquake, tsunami flag, or PAGER Yellow+ alert occurs during a sweep where Slack or push notification tools are not available, surface a bold **Safety Escalation** item at the bottom of the SitRep and persist it via `storeBriefEntry`.
