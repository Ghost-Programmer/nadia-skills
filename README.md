# Nadia Skills Repository (`agentskills.io` Open Standard)

Official public repository of procedural agent skills, bundled executable scripts, and operational directives for the **Nadia AI** cognitive assistant platform, fully compliant with the open **[agentskills.io](https://agentskills.io)** standard.

---

## 📋 Overview

Skills in Nadia are modular, procedural capability packages that instruct cognitive AI agents and specialized staff personas on how to execute domain tasks, invoke Spring AI `@NadiaTool` functions, run bundled helper scripts, and coordinate multi-agent workflows.

All skills in this repository adhere to the **open [agentskills.io](https://agentskills.io) specification**, enabling:
- **Community Interoperability**: Seamless import of community-built `agentskills.io` skills from GitHub repositories, local skill directories (`📂 Import Folder...`), or portable `.zip` archives (`📦 Import ZIP...`).
- **Agent-Generated Skill Sharing**: Normalizing (`✓ Normalize (agentskills.io)`) and exporting (`📦 Share / Export (.zip)`) skills authored by Nadia or users into portable `agentskills.io` packages (`<skill-name>/SKILL.md`, `scripts/`, `references/`, `assets/`).
- **Progressive Disclosure**: Bundled `scripts/`, `references/`, and `assets/` subdirectories are automatically discovered and indexed on demand without bloating the agent's base context window.

---

## 📂 Repository Structure

Skills are organized into domain category directories under `./skills/`:

```text
nadia-skills/
├── README.md
└── skills/
    ├── TEMPLATE.md                             # Official base template for authoring agentskills.io SKILL.md files
    ├── collaboration/
    │   ├── ask-me/SKILL.md                     # Interactive user decision and clarification prompts
    │   ├── handoff/SKILL.md                    # Inter-staff task delegation and @<StaffName> context transfers
    │   └── question/SKILL.md                   # Multi-question diagnostic polling and requirements capture
    ├── communication/
    │   └── notification/SKILL.md               # Proactive desktop, audio, and Slack (#general / #alert) notifications
    ├── development/
    │   ├── antigravity/SKILL.md                # Antigravity (agy) multi-file code generation CLI orchestration
    │   ├── app-market-intel/                   # AppGoat & App Store rankings, ratings & competitor teardowns
    │   │   ├── SKILL.md
    │   │   └── scripts/app_market.py
    │   ├── architect/SKILL.md                  # Architectural Design Documents (doc/add/) & multi-tier whiteboards
    │   ├── create-a-skill/SKILL.md             # Procedural skill authoring & agentskills.io packaging guide
    │   ├── design-assets/                      # Iconify SVG icons, Colormind AI palettes & DummyImage placeholders
    │   │   ├── SKILL.md
    │   │   └── scripts/design_assets.py
    │   ├── github/SKILL.md                     # Git version control, branch management, and PR triage
    │   ├── product-manager/SKILL.md            # Product Specifications (doc/spec/), teardowns & Kanban backlogs
    │   ├── project/SKILL.md                    # Sandbox workspace switching (startProject / stopProject) & lifecycle
    │   ├── quality-engineer/SKILL.md           # Test strategies (doc/test/), automated suites & defect triage
    │   ├── software-engineer/SKILL.md          # Full-stack implementation (Android, JavaFX, Angular, Spring Boot)
    │   ├── ui-designer/SKILL.md                # Material 3 design tokens, JavaFX CSS & .whiteboard wireframes
    │   └── vulnerability-audit/                # OSV.dev & CISA KEV dependency & CVE vulnerability auditing
    │       ├── SKILL.md
    │       └── scripts/vuln_audit.py
    ├── finance/
    │   ├── crypto/                             # CoinGecko cryptocurrency spot prices, rankings & market charts
    │   │   ├── SKILL.md
    │   │   └── scripts/crypto_api.py
    │   ├── forex/                              # Currency-API foreign exchange rates & conversions (150+ currencies)
    │   │   ├── SKILL.md
    │   │   └── scripts/forex_api.py
    │   ├── macro-economics/                    # FRED & US BLS CPI inflation, Fed rates, GDP & Treasury yields
    │   │   ├── SKILL.md
    │   │   └── scripts/macro_economics.py
    │   ├── sec-filings/                        # SEC EDGAR 10-K/10-Q/8-K/Form 4 filings & XBRL US-GAAP facts
    │   │   ├── SKILL.md
    │   │   └── scripts/sec_edgar.py
    │   └── stocks/                             # Yahoo Finance market data, quotes, fundamentals & watchlists
    │       ├── SKILL.md
    │       └── scripts/finance_api.py
    ├── genealogy/
    │   ├── family-analysis/                    # Kinship calculation, MRCA, shared DNA (cM) & pedigree charts
    │   │   ├── SKILL.md
    │   │   └── scripts/family_analyzer.py
    │   ├── gedcom/                             # GEDCOM 5.5/7.0 parser, validation, RAG fact extraction & vitals
    │   │   ├── SKILL.md
    │   │   └── scripts/gedcom_tool.py
    │   └── record-matching/                    # Historical record matching (Census, SSDI), Soundex & alias scoring
    │       ├── SKILL.md
    │       └── scripts/record_matcher.py
    ├── geo/
    │   ├── air-quality/                        # US EPA AirNow & AQICN global AQI, PM2.5, Ozone & smoke advisories
    │   │   ├── SKILL.md
    │   │   └── scripts/air_quality.py
    │   ├── alltrails/SKILL.md                  # Trailhead routing, elevation profiles, and hiking logistics
    │   ├── aviation/SKILL.md                   # OpenSky Network live regional aircraft tracking and telemetry
    │   ├── earthquakes-hazards/                # USGS real-time global earthquakes & river/stream water gauges
    │   │   ├── SKILL.md
    │   │   └── scripts/usgs_hazards.py
    │   ├── field-geology-companion/            # ICS geologic time scale, strike/dip calculators & NOAA declination
    │   │   ├── SKILL.md
    │   │   └── scripts/field_geology.py
    │   ├── flight-tracker/SKILL.md             # Single-target aircraft/satellite tracking with auto-pan World Map
    │   ├── fossils-paleobiology/               # Paleobiology Database (PBDB) fossil occurrences, taxa & strata
    │   │   ├── SKILL.md
    │   │   └── scripts/pbdb_query.py
    │   ├── geologic-maps/                      # Macrostrat bedrock geology, formations, lithology & strat columns
    │   │   ├── SKILL.md
    │   │   └── scripts/macrostrat_query.py
    │   ├── location/                           # Coordinates, reverse geocoding, and place resolution
    │   │   ├── SKILL.md
    │   │   └── scripts/geocoding.py
    │   ├── map/SKILL.md                        # Interactive World Map markers, viewports, and layer controls
    │   ├── maritime-ais/                       # AIS Trail & Digitraffic live marine vessel MMSI tracking
    │   │   ├── SKILL.md
    │   │   └── scripts/maritime_ais.py
    │   ├── minerals-rocks/                     # Offline 66-mineral ID, Mindat API, USGS MRDS & rock ID keys
    │   │   ├── SKILL.md
    │   │   ├── references/rock_mineral_id_key.md
    │   │   └── scripts/mineral_lookup.py
    │   ├── national-parks/                     # US National Park Service (NPS) alerts, campgrounds & iNaturalist
    │   │   ├── SKILL.md
    │   │   └── scripts/parks_wildlife.py
    │   ├── satellite/SKILL.md                  # N2YO orbital satellite pass predictions and live tracking
    │   ├── terrain-soils/                      # USGS EPQS lidar elevation profiles & USDA NRCS Soil Data Access
    │   │   ├── SKILL.md
    │   │   └── scripts/terrain_soil.py
    │   ├── volcano-hazards/                    # USGS Volcano HANS alert levels, aviation codes & CAP notices
    │   │   ├── SKILL.md
    │   │   └── scripts/volcano_monitor.py
    │   └── weather/                            # Real-time Open-Meteo weather telemetry, forecasts & alerts
    │       ├── SKILL.md
    │       └── scripts/weather.py
    ├── hardware/
    │   ├── bambu/SKILL.md                      # Bambu Lab 3D printer MQTT telemetry, job control & HMS diagnostics
    │   ├── camera/SKILL.md                     # USB/ONVIF/IP & Bambu 3D printer cameras (~/.nadia/captures)
    │   ├── hue/SKILL.md                        # Philips Hue smart bridge & lighting control
    │   └── plaud/                              # Plaud Note audio recording sync, transcription & AI summaries
    │       ├── SKILL.md
    │       └── scripts/plaud_cli.py
    ├── media/
    │   ├── wordpress/                          # Multi-site WordPress REST API publishing and draft management
    │   │   ├── SKILL.md
    │   │   └── scripts/wordpress_api.py
    │   └── ytmusic/                            # YouTube Music search, playback, and playlist management
    │       ├── SKILL.md
    │       └── scripts/ytmusic_cli.py
    ├── medical/
    │   ├── dailymed-labels/                    # NLM DailyMed FDA SPL package inserts, boxed warnings & media
    │   │   ├── SKILL.md
    │   │   └── scripts/dailymed_lookup.py
    │   ├── drug-interactions/                  # Multi-layer FDA SPL drug-drug, duplicate therapy & allergy checks
    │   │   ├── SKILL.md
    │   │   └── scripts/interaction_check.py
    │   ├── medication-cabinet/                 # Personal med list manager, refill alerts, FDA recalls & visit export
    │   │   ├── SKILL.md
    │   │   └── scripts/med_cabinet.py
    │   ├── patient-drug-guide/                 # MedlinePlus Connect plain-language guides, CMS NADAC pricing & generics
    │   │   ├── SKILL.md
    │   │   └── scripts/patient_drug_guide.py
    │   ├── pill-identifier/                    # Pill imprint/color/shape lookup & 10/11-digit NDC resolution
    │   │   ├── SKILL.md
    │   │   └── scripts/pill_id.py
    │   └── rxnorm-lookup/                      # NLM RxNorm & RxClass normalization (RxCUI, NDC, ATC/EPC/VA)
    │       ├── SKILL.md
    │       └── scripts/rxnorm_lookup.py
    ├── productivity/
    │   ├── brief/SKILL.md                      # Daily intelligence brief persistence, synthesis, and anti-duplication
    │   ├── calendar/SKILL.md                   # Google Calendar scheduling, conflict checks & pre-meeting alarms
    │   ├── contacts/SKILL.md                   # Google Contacts lookup and directory synchronization
    │   ├── docs/skills.md                      # Google Workspace (gws) CLI reference index
    │   ├── documents/SKILL.md                  # Google Docs authoring and structured document formatting
    │   ├── drive/SKILL.md                      # Google Drive file queries, uploads, and report ingestion
    │   ├── email/SKILL.md                      # Gmail IMAP IDLE push intake, labeling & Draft_Created anti-duplication
    │   ├── note/SKILL.md                       # Quick notes and executive scratchpad capture
    │   ├── parcel-tracker/                     # WhereParcel shipment tracking across USPS, UPS, FedEx & DHL
    │   │   ├── SKILL.md
    │   │   └── scripts/parcel_tracker.py
    │   ├── presentations/SKILL.md              # Google Slides presentation creation and deck structuring
    │   ├── public-holidays/                    # Nager.Date public/bank holidays & long weekends (100+ countries)
    │   │   ├── SKILL.md
    │   │   └── scripts/public_holidays.py
    │   ├── spreadsheets/SKILL.md               # Google Sheets and CSV tabular data workflows
    │   └── tasks/SKILL.md                      # Google Tasks and action item management
    ├── research/
    │   ├── academic-papers/                    # arXiv, Europe PMC, Crossref & Open Library scientific paper search
    │   │   ├── SKILL.md
    │   │   └── scripts/academic_search.py
    │   ├── blogwatcher/SKILL.md                # Competitor & tech blog RSS/Atom monitoring (watchBlog)
    │   ├── chronicling-america/                # Library of Congress Chronicling America newspapers & Internet Archive
    │   │   ├── SKILL.md
    │   │   └── scripts/historical_archive.py
    │   ├── database/SKILL.md                   # Dynamic SQL query execution and schema inspection
    │   ├── dossier/                            # Comprehensive subject investigations & dossier compilation
    │   │   ├── SKILL.md
    │   │   └── scripts/dossier_helper.py
    │   ├── historical-chronology/              # Julian/Gregorian calendars, tombstone age, US CPI & archival citations
    │   │   ├── SKILL.md
    │   │   └── scripts/chronology_tool.py
    │   ├── historical-gazetteer/               # Pleiades, World Historical Gazetteer & Wikidata historic place mapping
    │   │   ├── SKILL.md
    │   │   └── scripts/historical_gazetteer.py
    │   ├── loc-collections-maps/               # Library of Congress historic maps, photos, manuscripts & collections
    │   │   ├── SKILL.md
    │   │   └── scripts/loc_collections.py
    │   ├── museum-cultural-archives/           # Met Museum, DPLA & Smithsonian Open Access primary source archives
    │   │   ├── SKILL.md
    │   │   └── scripts/museum_archives.py
    │   ├── national-archives/                  # US National Archives (NARA) Catalog API v2 records & transcriptions
    │   │   ├── SKILL.md
    │   │   └── scripts/nara_search.py
    │   ├── news-wire/                          # HackerNews, NewsData.io & GNews breaking news & tech wire search
    │   │   ├── SKILL.md
    │   │   └── scripts/news_wire.py
    │   ├── web-research/SKILL.md               # Multi-source web research, fact verification & citation synthesis
    │   └── wikipedia-wikidata/                 # Wikipedia articles/summaries, On This Day & Wikidata entities
    │       ├── SKILL.md
    │       └── scripts/wiki_lookup.py
    ├── scouting/
    │   ├── campout-logistics/                  # Patrol packing lists, menus, duty rosters & Recreation.gov campsites
    │   │   ├── SKILL.md
    │   │   └── scripts/campout_planner.py
    │   ├── eagle-project-planner/              # Eagle Scout Service Project workbook templates, BOM & timelines
    │   │   ├── SKILL.md
    │   │   ├── assets/eagle_workbook_template.md
    │   │   └── scripts/project_budget.py
    │   ├── merit-badge-advisor/                # Merit badge catalog, 14 Eagle slots audit & troop cohort matching
    │   │   ├── SKILL.md
    │   │   ├── references/merit_badges_catalog.json
    │   │   └── scripts/badge_matcher.py
    │   ├── scoutcraft-field-guide/             # Knots, lashings, compass bearing/declination & EDGE clinic plans
    │   │   ├── SKILL.md
    │   │   ├── references/scoutcraft_skills.md
    │   │   └── scripts/orienteering_calc.py
    │   ├── scouting-advancement/               # Scoutbook CSV/PDF parsing, rank audits & time-gated clock tracking
    │   │   ├── SKILL.md
    │   │   ├── references/rank_requirements.json
    │   │   └── scripts/scoutbook_parser.py
    │   ├── scouting-safety/                    # Guide to Safe Scouting SAFE audits, weather risk & AHMR checks
    │   │   ├── SKILL.md
    │   │   ├── references/guide_to_safe_scouting.md
    │   │   └── scripts/safety_checklist.py
    │   └── troop-program-planner/              # 7-part meeting plans, PLC agendas, Courts of Honor & BoR prompts
    │       ├── SKILL.md
    │       ├── assets/troop_meeting_template.md
    │       └── scripts/program_calendar.py
    ├── system/
    │   ├── datetime/SKILL.md                   # System clock, timezone awareness, and ISO-8601 timestamping
    │   ├── docker/SKILL.md                     # Docker container, image, volume, and network lifecycle management
    │   ├── general/SKILL.md                    # Sandbox shell command execution (executeSessionCommand)
    │   ├── memory/SKILL.md                     # Semantic PGVector episodic memory recall & fact persistence
    │   ├── network/SKILL.md                    # Zero-trust network approval, Nmap LAN topology & port auditing
    │   └── threat-intel/                       # AbuseIPDB, Shodan & VirusTotal cybersecurity threat intelligence
    │       ├── SKILL.md
    │       └── scripts/threat_intel.py
    └── writing/
        ├── clean-writing/SKILL.md              # AP-style journalism, tone discipline, and prose editing
        └── lexicon/                            # Free Dictionary definitions, phonetics, synonyms & PoetryDB verse
            ├── SKILL.md
            └── scripts/lexicon_lookup.py
```

---

## 🧩 Available Procedural Skills Catalog

| Category | `agentskills.io` Name | Display Name | Bound Tools / Bundled Scripts | Summary |
| :--- | :--- | :--- | :--- | :--- |
| **collaboration** | `ask-me` | `AskMeSkill` | *(Conversational protocol)* | Interactive user clarification and decision-point prompting. |
| **collaboration** | `handoff` | `HandoffSkill` | *(Inter-staff `@<StaffName>` protocol)* | Multi-agent task delegation and context handoff across staff specialists. |
| **collaboration** | `question` | `QuestionSkill` | *(Conversational protocol)* | Structured multi-question requirements gathering. |
| **communication** | `notification` | `NotificationSkill` | `sendSlackNotification`, `getSlackNotificationChannel` | Desktop notifications and Slack (`#general` / `#alert`) dispatches. |
| **development** | `antigravity` | `AntigravitySkill` | `executeSessionCommand` | Orchestrating Google Antigravity (`agy`) CLI for code generation and static analysis. |
| **development** | `app-market-intel` | `AppMarketIntelSkill` | `executeSessionCommand`, `scripts/app_market.py` (`nadia.prop.appgoat.apiKey`) | Mobile and desktop app store rankings, user ratings, and competitor teardowns. |
| **development** | `architect` | `ArchitectSkill` | `cloneRepository`, `generateDiagram`, `renderMermaidDiagram`, `getWhiteboardDiagramState`, `executeSessionCommand` | Architectural Design Documents (`doc/add/`) and multi-tier `.whiteboard` diagrams. |
| **development** | `create-a-skill` | `CreateSkillSkill` | *(Skill authoring guide)* | Authoring, validating, and packaging `agentskills.io`-compliant skills. |
| **development** | `design-assets` | `DesignAssetsSkill` | `executeSessionCommand`, `scripts/design_assets.py` | 200k+ open-source SVG icons (Iconify), AI 5-color UI palettes (Colormind), and placeholders. |
| **development** | `github` | `GitHubSkill` | `cloneRepository`, `executeSessionCommand` | Git repository cloning, branching, commits, and pull request workflows. |
| **development** | `product-manager` | `ProductManagerSkill` | `startProject`, `stopProject`, `createCard`, `moveCard`, `listCards`, `storeBriefEntry`, `executeSessionCommand` | Trending app teardowns, PRDs (`doc/spec/`), MoSCoW scoping, and Kanban backlogs. |
| **development** | `project` | `ProjectSkill` | `startProject`, `stopProject`, `listProjects` | Switching and isolating project workspace sandboxes under `~/.nadia/session/projects/`. |
| **development** | `quality-engineer` | `QualityEngineerSkill` | `startProject`, `stopProject`, `createCard`, `moveCard`, `executeSessionCommand` | Test plans (`doc/test/`), automated test execution, and Kanban bug triage. |
| **development** | `software-engineer` | `SoftwareEngineerSkill` | `startProject`, `stopProject`, `moveCard`, `dockerListContainers`, `dockerStartContainer`, `executeSessionCommand` | Full-stack Android, JavaFX, Angular, and Spring Boot implementation (`ai.nadia`). |
| **development** | `ui-designer` | `UiDesignerSkill` | `startProject`, `stopProject`, `generateDiagram`, `getWhiteboardDiagramState`, `executeSessionCommand` | Material 3 tokens, splash screen credits, JavaFX CSS, and `.whiteboard` wireframes. |
| **development** | `vulnerability-audit` | `VulnerabilityAuditSkill` | `executeSessionCommand`, `scripts/vuln_audit.py` | Open-source dependency and CVE auditing via OSV.dev and CISA KEV catalog. |
| **finance** | `crypto` | `CryptoSkill` | `executeSessionCommand`, `scripts/crypto_api.py` (`nadia.prop.coingecko.apiKey`) | Real-time CoinGecko cryptocurrency spot prices, rankings, trending coins, and charts. |
| **finance** | `forex` | `ForexSkill` | `executeSessionCommand`, `scripts/forex_api.py` | Foreign exchange rates and currency conversion across 150+ currencies via Currency-API. |
| **finance** | `macro-economics` | `MacroEconomicsSkill` | `executeSessionCommand`, `scripts/macro_economics.py` (`nadia.prop.fred.apiKey`) | Macroeconomic indicators (CPI, Fed Funds rate, GDP, Treasury yields, unemployment) via FRED & BLS. |
| **finance** | `sec-filings` | `SecFilingsSkill` | `executeSessionCommand`, `scripts/sec_edgar.py` (`nadia.prop.sec.userAgent`, `nadia.prop.arkleon.apiKey`) | SEC EDGAR corporate filings (10-K, 10-Q, 8-K, Form 4) and XBRL US-GAAP financial facts. |
| **finance** | `stocks` | `StockAnalysisSkill` | `executeSessionCommand`, `scripts/finance_api.py` | Real-time Yahoo Finance stock quotes, fundamentals, and market sweeps. |
| **genealogy** | `family-analysis` | `FamilyAnalysisSkill` | `executeSessionCommand`, `scripts/family_analyzer.py` | Kinship path calculation, MRCA discovery, shared DNA (cM), and pedigree charts. |
| **genealogy** | `gedcom` | `GedcomSkill` | `executeSessionCommand`, `saveMemory`, `scripts/gedcom_tool.py` | GEDCOM 5.5/7.0 parsing, tree validation, anomaly checks, and RAG memory extraction. |
| **genealogy** | `record-matching` | `RecordMatchingSkill` | `executeSessionCommand`, `scripts/record_matcher.py` | Historical record matching (Census, SSDI, Find A Grave) and Soundex scoring. |
| **geo** | `air-quality` | `AirQualitySkill` | `showMap`, `setMapAirQualityView`, `setFlag`, `scripts/air_quality.py` (`nadia.prop.airnow.apiKey`, `nadia.prop.aqicn.apiKey`) | Real-time AirNow & AQICN Air Quality Index (AQI), PM2.5, Ozone, and smoke advisories. |
| **geo** | `alltrails` | `AllTrailsSkill` | `executeSessionCommand` | Trail discovery, distance/elevation analysis, and outdoor trek matching. |
| **geo** | `aviation` | `AviationSkill` | `trackPlanes`, `startContinuousPlaneTracking`, `stopContinuousPlaneTracking`, `getPlaneTrackingStatus` | Regional live aircraft radar sweeps via OpenSky Network. |
| **geo** | `earthquakes-hazards` | `EarthquakesHazardsSkill` | `showMap`, `setFlag`, `executeSessionCommand`, `scripts/usgs_hazards.py` | Real-time global USGS earthquakes and US river/stream gauges with World Map plotting. |
| **geo** | `field-geology-companion` | `FieldGeologyCompanionSkill` | `executeSessionCommand`, `scripts/field_geology.py` (`nadia.prop.noaa.geomagApiKey`) | Offline ICS geologic time scale, structural strike/dip calculators, NOAA declination, and outcrop logs. |
| **geo** | `flight-tracker` | `FlightTrackerSkill` | `trackFlight`, `stopTrackingFlight`, `getTrackedFlightStatus`, `recenterOnTrackedFlight`, `centerMap`, `setMapView`, `storeBriefEntry` | Single-target aircraft/satellite lock, 18% viewport edge auto-recentering, and FAA registry briefings. |
| **geo** | `fossils-paleobiology` | `FossilsPaleobiologySkill` | `showMap`, `setFlag`, `executeSessionCommand`, `scripts/pbdb_query.py` | Paleobiology Database (PBDB) fossil occurrences, extinct taxa, strata, and geologic intervals. |
| **geo** | `geologic-maps` | `GeologicMapsSkill` | `showMap`, `setFlag`, `executeSessionCommand`, `scripts/macrostrat_query.py` | Macrostrat bedrock geology, formations, lithologies, and stratigraphic columns with World Map plotting. |
| **geo** | `location` | `LocationSkill` | `getGeoLocation`, `executeSessionCommand`, `scripts/geocoding.py` | Coordinate resolution, IP geolocation, and reverse geocoding. |
| **geo** | `map` | `MapSkill` | `centerMap`, `setMapView`, `showMap`, `clearMap` | Interactive World Map viewport control and geospatial plotting. |
| **geo** | `maritime-ais` | `MaritimeAisSkill` | `showMap`, `setMapNauticalView`, `plotObject`, `scripts/maritime_ais.py` (`nadia.prop.aistrail.apiKey`) | Live marine vessel MMSI tracking, SOG/COG telemetry, and OpenSeaMap plotting. |
| **geo** | `minerals-rocks` | `MineralsRocksSkill` | `showMap`, `setFlag`, `executeSessionCommand`, `scripts/mineral_lookup.py` (`nadia.prop.mindat.apiKey`) | Offline 66-mineral identifier, rock/mineral field keys, Mindat API, and USGS MRDS localities. |
| **geo** | `national-parks` | `NationalParksSkill` | `showMap`, `setFlag`, `scripts/parks_wildlife.py` (`nadia.prop.nps.apiKey`) | US National Park Service alerts, trail closures, campgrounds, and iNaturalist wildlife sightings. |
| **geo** | `satellite` | `SatelliteSkill` | `trackSatellites`, `startContinuousSatelliteTracking`, `stopContinuousSatelliteTracking`, `getSatelliteTrackingStatus` | N2YO orbital satellite tracking and pass predictions. |
| **geo** | `terrain-soils` | `TerrainSoilsSkill` | `showMap`, `setFlag`, `executeSessionCommand`, `scripts/terrain_soil.py` | USGS EPQS lidar elevation profiles and USDA NRCS Soil Data Access (SSURGO/STATSGO) soil taxonomy. |
| **geo** | `volcano-hazards` | `VolcanoHazardsSkill` | `showMap`, `setFlag`, `executeSessionCommand`, `scripts/volcano_monitor.py` | USGS Volcano HANS elevated alerts, aviation color codes, observatory notices, and World Map plotting. |
| **geo** | `weather` | `WeatherSkill` | `weather`, `executeSessionCommand`, `scripts/weather.py` | Live meteorological conditions, multi-day forecasts, and storm alerts. |
| **hardware** | `bambu` | `BambuSkill` | `listPrinters`, `getPrinterStats`, `startPrinterMonitor`, `startPrintJob`, `pausePrintJob`, `resumePrintJob`, `stopPrintJob` | Bambu Lab 3D printer telemetry, job control, HMS diagnostics, and zero-trust guard. |
| **hardware** | `camera` | `CameraSkill` | `listCameras`, `discoverCameras`, `connectCamera`, `disconnectCamera`, `takePhoto`, `startRecording`, `stopRecording`, `openCameraViewer` | USB/IP/ONVIF and Bambu 3D printer chamber camera streaming and captures (`~/.nadia/captures`). |
| **hardware** | `hue` | `PhilipsHueSkill` | `listHueLights`, `setHueLightState`, `setHueLightColor`, `discoverHueBridges` | Philips Hue smart lighting discovery, dimming, and color control. |
| **hardware** | `plaud` | `PlaudSkill` | `executeSessionCommand`, `scripts/plaud_cli.py` | Plaud Note voice recording synchronization, transcription, and summaries. |
| **media** | `wordpress` | `WordpressSkill` | `getWordpressSitesList`, `publishWordpressPost`, `scripts/wordpress_api.py` | Multi-site WordPress article publishing and media management. |
| **media** | `ytmusic` | `YouTubeMusicSkill` | `executeSessionCommand`, `scripts/ytmusic_cli.py` | YouTube Music search, track playback, and playlist curation. |
| **medical** | `dailymed-labels` | `DailymedLabelsSkill` | `executeSessionCommand`, `scripts/dailymed_lookup.py` | Official FDA SPL package inserts, boxed warnings, dosing, contraindications, and media via DailyMed v2. |
| **medical** | `drug-interactions` | `DrugInteractionsSkill` | `executeSessionCommand`, `scripts/interaction_check.py` (`nadia.prop.openfda.apiKey`) | Multi-layer drug-drug interaction, duplicate therapy class, and allergy cross-reactivity screening via RxNorm/RxClass/openFDA SPL. |
| **medical** | `medication-cabinet` | `MedicationCabinetSkill` | `executeSessionCommand`, `storeBriefEntry`, `searchMemory`, `saveMemory`, `scripts/med_cabinet.py` | Local medication list management, refill reminders, live FDA recall checks, and doctor-visit Markdown export. |
| **medical** | `patient-drug-guide` | `PatientDrugGuideSkill` | `executeSessionCommand`, `scripts/patient_drug_guide.py` | Plain-language MedlinePlus Connect drug guides, CMS Medicaid NADAC pricing benchmarks, and generic equivalents. |
| **medical** | `pill-identifier` | `PillIdentifierSkill` | `executeSessionCommand`, `scripts/pill_id.py` (`nadia.prop.openfda.apiKey`) | Pill identification by imprint/color/shape and 10/11-digit NDC resolution via openFDA, DailyMed, and RxNorm. |
| **medical** | `rxnorm-lookup` | `RxnormLookupSkill` | `executeSessionCommand`, `scripts/rxnorm_lookup.py` | NLM RxNorm & RxClass normalization between brand/generic names, active ingredients, RxCUI, NDC, and drug classes. |
| **productivity** | `brief` | `BriefSkill` | `storeBriefEntry`, `appendBriefEntry`, `getBriefEntries`, `deleteBriefEntry`, `clearBriefEntries` | Persistent daily brief logging, categorization, and anti-duplication cleanup. |
| **productivity** | `calendar` | `CalendarSkill` | `executeSessionCommand` (`gws calendar`) | Google Calendar event scheduling, free/busy checks, and pre-meeting alarms. |
| **productivity** | `contacts` | `ContactsSkill` | `executeSessionCommand` (`gws people`) | Google Contacts lookup and VIP contact synchronization. |
| **productivity** | `documents` | `DocumentsSkill` | `executeSessionCommand` (`gws docs`) | Google Docs creation, reading, and structured content updates. |
| **productivity** | `drive` | `DriveSkill` | `executeSessionCommand` (`gws drive`) | Google Drive file search, upload/download, and PDF/Sheet export. |
| **productivity** | `email` | `EmailSkill` | `executeSessionCommand` (`gws gmail`) | Gmail triage, labeling, and reply drafting with `Draft_Created` anti-duplication. |
| **productivity** | `note` | `NoteSkill` | `storeBriefEntry`, `saveMemory` | Quick executive notes and scratchpad persistence. |
| **productivity** | `parcel-tracker` | `ParcelTrackerSkill` | `executeSessionCommand`, `scripts/parcel_tracker.py` (`nadia.prop.whereparcel.apiKey`) | Package tracking across USPS, UPS, FedEx, DHL, and global postal carriers via WhereParcel. |
| **productivity** | `presentations` | `PresentationsSkill` | `executeSessionCommand` (`gws slides`) | Google Slides deck generation and slide updates. |
| **productivity** | `public-holidays` | `PublicHolidaysSkill` | `executeSessionCommand`, `scripts/public_holidays.py` | Public, bank, and federal holidays and long weekends across 100+ countries via Nager.Date. |
| **productivity** | `spreadsheets` | `SpreadsheetsSkill` | `executeSessionCommand` (`gws sheets`) | Google Sheets reading, row appending, and tabular formulas. |
| **productivity** | `tasks` | `TasksSkill` | `executeSessionCommand` (`gws tasks`) | Google Tasks list and action item management. |
| **research** | `academic-papers` | `AcademicPapersSkill` | `executeSessionCommand`, `scripts/academic_search.py` | Peer-reviewed scientific papers, preprints, DOIs, and books across arXiv, Europe PMC, Crossref & Open Library. |
| **research** | `blogwatcher` | `BlogWatcherSkill` | `watchBlog`, `storeBriefEntry` | Automated RSS/Atom tech and competitor blog monitoring. |
| **research** | `chronicling-america` | `ChroniclingAmericaSkill` | `executeSessionCommand`, `scripts/historical_archive.py` | Library of Congress Chronicling America historic US newspapers (1770–1963) & Internet Archive search. |
| **research** | `database` | `DatabaseSkill` | `executeSqlQuery`, `listDatabaseTables`, `describeDatabaseTable` | Relational & PGVector database schema inspection and read-only SQL queries. |
| **research** | `dossier` | `DossierSkill` | `executeSessionCommand`, `searchMemory`, `saveMemory`, `scripts/dossier_helper.py` | Deep-dive subject dossiers stored in `~/.nadia/session/brain/`. |
| **research** | `historical-chronology` | `HistoricalChronologySkill` | `executeSessionCommand`, `scripts/chronology_tool.py` | Julian/Gregorian calendar conversion, tombstone birth-date math, US CPI inflation (1774–2026), regnal years, and archival citations. |
| **research** | `historical-gazetteer` | `HistoricalGazetteerSkill` | `showMap`, `setFlag`, `executeSessionCommand`, `scripts/historical_gazetteer.py` | Ancient and historic place-name geocoding via Pleiades, World Historical Gazetteer, and Wikidata with World Map plotting. |
| **research** | `loc-collections-maps` | `LocCollectionsMapsSkill` | `executeSessionCommand`, `scripts/loc_collections.py` | Keyless Library of Congress historic maps (Sanborn, Civil War), photographs, manuscripts, and collections search. |
| **research** | `museum-cultural-archives` | `MuseumCulturalArchivesSkill` | `executeSessionCommand`, `scripts/museum_archives.py` (`nadia.prop.dpla.apiKey`, `nadia.prop.smithsonian.apiKey`) | Cross-institutional primary source and artifact discovery across Met Museum (keyless), DPLA, and Smithsonian Open Access. |
| **research** | `national-archives` | `NationalArchivesSkill` | `executeSessionCommand`, `scripts/nara_search.py` (`nadia.prop.nara.apiKey`) | US National Archives (NARA) Catalog API v2 federal records, census schedules, military files, and transcriptions. |
| **research** | `news-wire` | `NewsWireSkill` | `executeSessionCommand`, `scripts/news_wire.py` (`nadia.prop.newsdata.apiKey`, `nadia.prop.gnews.apiKey`) | Breaking news and tech wire stories via HackerNews, NewsData.io, and GNews. |
| **research** | `web-research` | `WebResearchSkill` | `executeSessionCommand`, `searchMemory`, `saveMemory`, `storeBriefEntry` | Multi-source web research, cross-verification, and cited summaries. |
| **research** | `wikipedia-wikidata` | `WikipediaWikidataSkill` | `executeSessionCommand`, `scripts/wiki_lookup.py` | Wikipedia article summaries, searches, On This Day events, and Wikidata Q-ID lookups. |
| **scouting** | `campout-logistics` | `CampoutLogisticsSkill` | `showMap`, `setFlag`, `executeSessionCommand`, `scripts/campout_planner.py` (`nadia.prop.recreationgov.apiKey`) | Patrol packing lists, scaled menus & budgets, rotating duty rosters, and Recreation.gov RIDB campsite discovery. |
| **scouting** | `eagle-project-planner` | `EagleProjectPlannerSkill` | `executeSessionCommand`, `startProject`, `stopProject`, `scripts/project_budget.py` | Eagle Scout Service Project workbook initialization, BOM/volunteer hour budgeting, and backward-planned timelines. |
| **scouting** | `merit-badge-advisor` | `MeritBadgeAdvisorSkill` | `executeSessionCommand`, `scripts/badge_matcher.py` | Structured merit badge catalog, 14 Eagle-required slot audits, Eagle Palms calculations, and troop clinic cohorts. |
| **scouting** | `scoutcraft-field-guide` | `ScoutcraftFieldGuideSkill` | `executeSessionCommand`, `scripts/orienteering_calc.py` (`nadia.prop.noaa.geomagApiKey`) | Knots, lashings, compass bearings, NOAA magnetic declination, pace counts, and EDGE instruction clinic plans. |
| **scouting** | `scouting-advancement` | `ScoutingAdvancementSkill` | `executeSessionCommand`, `startProject`, `stopProject`, `scripts/scoutbook_parser.py` | Scoutbook CSV/PDF parsing, Scout-to-Eagle rank audits, 18th-birthday cutoffs, and time-gated requirement clocks. |
| **scouting** | `scouting-safety` | `ScoutingSafetySkill` | `executeSessionCommand`, `scripts/safety_checklist.py` | Guide to Safe Scouting SAFE Checklist audits, YPT/two-deep leadership checks, NOAA heat/wind-chill risk, and AHMR tracking. |
| **scouting** | `troop-program-planner` | `TroopProgramPlannerSkill` | `executeSessionCommand`, `scripts/program_calendar.py` | 7-part Scouts BSA meeting plans, PLC agendas, Court of Honor scripts, and rank-tailored Board of Review prompts. |
| **system** | `datetime` | `DateTimeSkill` | `getCurrentDateTime` | System clock queries, timezone conversion, and timestamp generation. |
| **system** | `docker` | `DockerSkill` | `dockerListContainers`, `dockerStartContainer`, `dockerStopContainer`, `dockerContainerLogs`, `dockerInspectContainer` | Docker container, image, volume, and network management. |
| **system** | `general` | `GeneralSystemSkill` | `executeSessionCommand` | Safe sandbox command-line execution and local file operations. |
| **system** | `memory` | `MemorySkill` | `searchMemory`, `saveMemory`, `updateMemory`, `deleteMemory`, `listMemories` | Episodic vector memory search and long-term fact storage. |
| **system** | `network` | `NetworkSkill` | `checkNetworkApproval`, `approveCurrentNetwork`, `listApprovedNetworks`, `getNetworkTopology`, `scanPorts`, `dnsLookup`, `traceRoute` | Zero-trust network authorization, Nmap LAN topology sweeps, and port diagnostics. |
| **system** | `threat-intel` | `ThreatIntelSkill` | `executeSessionCommand`, `scripts/threat_intel.py` (`nadia.prop.abuseipdb.apiKey`, `nadia.prop.shodan.apiKey`, `nadia.prop.virustotal.apiKey`) | Cybersecurity IP reputation, internet-facing port exposure, and domain/hash threat intelligence. |
| **writing** | `clean-writing` | `CleanWritingSkill` | *(Editorial protocol)* | AP-style prose formatting, clarity, and tone guidelines. |
| **writing** | `lexicon` | `LexiconSkill` | `executeSessionCommand`, `scripts/lexicon_lookup.py` | Word definitions, IPA phonetics, synonyms, antonyms (Free Dictionary API), and classic poetry (PoetryDB). |

---

## 🛠️ `SKILL.md` Format Specification (`agentskills.io` Open Standard)

Every skill directory contains a required `SKILL.md` file with YAML frontmatter compliant with the [agentskills.io specification](https://agentskills.io), followed by procedural Markdown instructions and optional `scripts/`, `references/`, and `assets/` subdirectories (see [`skills/TEMPLATE.md`](skills/TEMPLATE.md) for the official starter template):

| Frontmatter Field | Required | Specification |
| :--- | :--- | :--- |
| **`name`** | **Yes** | Lowercase kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`), 1–64 chars, matching the parent skill directory name (e.g., `create-a-skill`, `flight-tracker`). |
| **`description`** | **Yes** | Non-empty summary (1–1024 chars) explaining **what** the skill does and **when** the agent should trigger it. |
| **`license`** | Optional | SPDX license identifier or bundled license reference (e.g., `Apache-2.0`, `MIT`). |
| **`compatibility`** | Optional | Environment or runtime requirements (up to 500 chars). |
| **`metadata`** | Optional | String key-value map (`author`, `version`, `category`, `display-name`). |
| **`allowed-tools`** | Optional | Space-delimited list of pre-approved tools per `agentskills.io` (merged and deduplicated with `tools`). |
| **`tools`** | Optional | YAML array of bound Nadia `@NadiaTool` names. |
| **`properties`** | Optional | YAML array of required `nadia.prop.*` configuration property keys (e.g., `[nadia.prop.n2yo.apiKey]`). Registered automatically with `NadiaPropertiesService` when the skill loads so the Settings UI displays them. |

```yaml
---
name: skill-name
description: Concise, actionable summary of what this skill does and the specific trigger conditions when the agent should use it (1-1024 characters).
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: general
  display-name: ExampleSkill
allowed-tools: toolName1 toolName2
tools: [toolName1, toolName2]
properties: []
---

# Example Skill Title

Overview and high-level directives explaining when and how the agent should utilize this capability.

## Operational Workflow

1. **Step 1**: Context and parameter validation...
2. **Step 2**: Tool or bundled script execution...
```

---

## ⚙️ Skill & Tool Properties (`nadia.prop.*`)

All configuration settings, API keys, credentials, and parameters required by procedural skills or tools are stored in `~/.nadia/nadia.properties` using the **`nadia.prop.`** prefix (for example: `nadia.prop.n2yo.apiKey`, `nadia.prop.opensky.username`, `nadia.prop.opensky.password`, `nadia.prop.webcams.windy.api-key`, `nadia.prop.windy.api-key`).

- **UI Configuration**: Users can view, add, edit, or delete any `nadia.prop.*` property in the **Settings ➔ Properties** tab (`SettingsWindowView`).
- **Agent & Tool Access**: Skills and agents can query or update `nadia.prop.*` settings via the `NadiaPropertiesTool` functions (`getNadiaProperty`, `setNadiaProperty`, `listNadiaProperties`, `deleteNadiaProperty`), and Java services/tools resolve them via `NadiaPropertiesService` or `@Value("${nadia.prop.<name>:}")`.

---

## 📥 Importing, Authoring & Sharing Skills in Nadia

1. **Install from GitHub (`agentskills.io` Repositories)**:
   - Open **Tools ➔ 🧩 Download & Install Skills...** (or click **📥 Install Skills** in the left **Procedural Skills** panel).
   - Enter `https://github.com/Ghost-Programmer/nadia-skills` or any community `agentskills.io` GitHub repository URL and click **🔍 Scan Repository**.
   - Select the skills to install or update and click **📥 Install Selected**. Nadia installs the skills into `~/.nadia/skills/` (along with `skills/TEMPLATE.md`) and reloads the skill registry immediately.
2. **Import Local Skill Folder or `.zip` Archive**:
   - In the Skill Installer dialog, click **📂 Import Folder...** or **📦 Import ZIP...** to import community-built `agentskills.io` skills (including `scripts/`, `references/`, and `assets/`) directly from disk.
3. **Author, Normalize & Share Agent-Generated Skills**:
   - Click **➕ Add Skill** in the Procedural Skills panel to scaffold a new skill from `skills/TEMPLATE.md`.
   - In the **Skill Editor**, click **✓ Normalize (agentskills.io)** to validate and format YAML frontmatter, or click **📦 Share / Export (.zip)** to bundle the skill directory (`SKILL.md`, `scripts/`, `references/`, `assets/`) into a portable `agentskills.io` `.zip` archive.

---

## 📄 License & Credits

Licensed under the Apache License, Version 2.0 (`Apache-2.0`).  
Copyright (c) 2026 Miller Software Solutions LLC. All rights reserved.
