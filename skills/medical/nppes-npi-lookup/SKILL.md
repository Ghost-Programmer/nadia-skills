---
name: nppes-npi-lookup
description: "Looks up US medical providers and healthcare organizations in the official CMS NPPES NPI Registry API v2.1 (https://npiregistry.cms.hhs.gov/api-page). Supports exact 10-digit NPI lookup, offline/live NPI Luhn check-digit validation, flexible multi-criteria searches (name, organization, specialty/taxonomy, city, state, ZIP, wildcards, pagination), and raw parameter queries."
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: medical
  display-name: NppesNpiLookupSkill
allowed-tools: executeSessionCommand searchMemory saveMemory storeBriefEntry
tools: [executeSessionCommand, searchMemory, saveMemory, storeBriefEntry]
properties: []
---

# CMS NPPES Medical Provider NPI Lookup Skill (`API v2.1`)

Queries the official, keyless **Centers for Medicare & Medicaid Services (CMS) NPPES NPI Registry Read API v2.1** (`https://npiregistry.cms.hhs.gov/api/?version=2.1`) to find, verify, and inspect US healthcare providers (`NPI-1` individuals) and healthcare organizations (`NPI-2` clinics, hospitals, pharmacies, laboratories).

---

## Setup Instructions

- **Keyless Public API**: No API key is required.
- **Python 3.10+ Runtime**: Uses Python's standard library only (zero `pip install` dependencies).
- **Bundled Script**: `~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py` (run via `executeSessionCommand`).

---

## 1. Core Subcommands & Flexible Query Examples

### 1.1 Exact 10-Digit NPI Lookup (`npi`)
Retrieves full provider/organization details, credentials, primary & secondary taxonomies, state license numbers, practice address, phone, and FHIR/Direct endpoints:

```bash
python ~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py npi 1245319599
python ~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py npi 1245319599 --format json
```

### 1.2 Validate a 10-Digit NPI Number (`validate`)
Checks the CMS ISO/IEC 7812 Luhn check digit (prefix `80840`) offline, or adds `--verify-live` to confirm active registration in NPPES:

```bash
python ~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py validate 1245319599 --verify-live
```

### 1.3 Flexible Multi-Criteria Search (`search`)
Combine any supported CMS NPPES v2.1 parameters—trailing `*` wildcards are supported after 2+ characters on names, specialties, cities, and postal codes:

| Flag | NPPES API Parameter | Notes |
| :--- | :--- | :--- |
| `--number` | `number` | Exact 10-digit NPI |
| `--type` / `--enumeration-type` | `enumeration_type` | `NPI-1` (individual) or `NPI-2` (organization) |
| `--first-name`, `--last-name` | `first_name`, `last_name` | Individual provider name (supports `*` wildcard) |
| `--first-name-alias` / `--no-first-name-alias` | `use_first_name_alias` | Include or disable nickname/alias matching |
| `--org-name` | `organization_name` | Hospital, clinic, or pharmacy name (supports `*`) |
| `--name-purpose` | `name_purpose` | `PROVIDER` or `AO` (Authorized Official) |
| `--specialty` / `--taxonomy` | `taxonomy_description` | Specialty name (e.g., `"Cardio*"`, `"Family Medicine"`, `"General Acute Care Hospital"`) |
| `--city`, `--state`, `--zip`, `--country` | `city`, `state`, `postal_code`, `country_code` | Geographic filters (`--state` must be paired with another filter) |
| `--address-purpose` | `address_purpose` | `LOCATION`, `MAILING`, `PRIMARY`, or `SECONDARY` |
| `--limit`, `--skip`, `--all-pages` | `limit`, `skip` | 1–200 per page, offset up to 1000, or auto-paginate |
| `--detailed`, `--format` | — | `markdown` (default), `json`, or `raw-json` |

**Example Queries:**

```bash
# Find cardiologists in Boston (ZIP 02114)
python ~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py search --type NPI-1 --specialty "Cardio*" --zip 02114 --limit 15

# Find a doctor by partial name and state
python ~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py search --first-name "Pat*" --last-name "Smith" --state NY --detailed

# Find hospitals / clinics by organization name and city
python ~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py search --type NPI-2 --org-name "Mayo*" --city "Rochester" --state MN

# Find pharmacies in a 3-digit ZIP prefix
python ~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py search --type NPI-2 --specialty "Pharmacy*" --zip "902*" --limit 25
```

### 1.4 Raw Key=Value Pass-Through (`raw`)
Pass any NPPES API v2.1 query parameters directly:

```bash
python ~/.nadia/skills/medical/nppes-npi-lookup/scripts/nppes_lookup.py raw --param enumeration_type=NPI-2 --param taxonomy_description="General Acute Care Hospital" --param postal_code=02114 --param limit=5 --format markdown
```

---

## 2. CMS API Constraints & Best Practices

- **Minimum Criteria**: `state` or `enumeration_type` alone is rejected by CMS—always pair them with at least one additional filter (such as `--city`, `--zip`, `--specialty`, `--last-name`, or `--org-name`).
- **Wildcard Rule**: Trailing `*` wildcards require at least **2 leading characters** (e.g., `Cardio*`, `021*`).
- **Pagination Cap**: CMS caps individual requests at `limit=200` and `skip=1000` (maximum 1,200 records per query). Narrow by ZIP/city/specialty if a search hits the cap.
- **Data Scope**: NPPES reflects publicly self-reported provider enumeration data; verify insurance network participation and active hospital privileges directly with the provider or payer.
