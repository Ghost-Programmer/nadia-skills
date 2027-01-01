#!/usr/bin/env python3
"""
Flexible CLI client for the CMS NPPES NPI Registry Read API v2.1
(https://npiregistry.cms.hhs.gov/api-page).

Uses Python 3.10+ standard library only (zero external dependencies).
Supports exact 10-digit NPI lookups, offline/live NPI Luhn check-digit validation,
multi-criteria provider & organization searches with wildcards and pagination,
and raw key=value pass-through queries.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

NPPES_API_URL = "https://npiregistry.cms.hhs.gov/api/"
NPPES_VERSION = "2.1"
USER_AGENT = "Nadia-NPPES-NPI-Lookup/1.0"


def validate_npi_luhn(npi: str) -> tuple[bool, str]:
    """Validates a 10-digit US NPI using the CMS ISO/IEC 7812 Luhn algorithm (prefix 80840)."""
    clean = (npi or "").strip()
    if len(clean) != 10 or not clean.isdigit():
        return False, "NPI must be exactly 10 numeric digits."
    # Prepend constant 80840 for US health applications (adds 24 to the Luhn sum)
    digits = [int(ch) for ch in clean]
    check_digit = digits[-1]
    body = digits[:-1]
    total = 24  # Luhn contribution of "80840"
    for idx, d in enumerate(reversed(body)):
        if idx % 2 == 0:
            doubled = d * 2
            total += doubled - 9 if doubled > 9 else doubled
        else:
            total += d
    expected = (10 - (total % 10)) % 10
    if check_digit == expected:
        return True, "Valid 10-digit NPI check digit."
    return False, f"Invalid NPI check digit (expected {expected}, got {check_digit})."


def query_nppes(params: dict[str, str], timeout: int = 20) -> dict[str, Any]:
    """Executes an HTTP GET request against the CMS NPPES API v2.1."""
    query = {"version": NPPES_VERSION}
    for k, v in params.items():
        if v is not None and str(v).strip() != "":
            query[k] = str(v).strip()

    url = f"{NPPES_API_URL}?{urllib.parse.urlencode(query)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw)
    except urllib.error.HTTPError as e:
        return {"Errors": [{"description": f"HTTP {e.code}: {e.reason}", "field": "http"}]}
    except urllib.error.URLError as e:
        return {"Errors": [{"description": f"Network error: {e.reason}", "field": "network"}]}
    except Exception as e:
        return {"Errors": [{"description": str(e), "field": "client"}]}


def extract_provider_summary(rec: dict[str, Any]) -> dict[str, Any]:
    """Normalizes an NPPES result record into a clean, readable structure."""
    basic = rec.get("basic") or {}
    enum_type = rec.get("enumeration_type", "")
    if enum_type == "NPI-1":
        parts = [
            basic.get("name_prefix", ""),
            basic.get("first_name", ""),
            basic.get("middle_name", ""),
            basic.get("last_name", ""),
            basic.get("name_suffix", ""),
        ]
        name = " ".join(p.strip() for p in parts if p and p.strip())
        cred = (basic.get("credential") or "").strip()
        if cred:
            name = f"{name}, {cred}"
    else:
        name = (basic.get("organization_name") or basic.get("name") or "Unknown Organization").strip()

    # Primary taxonomy (fallback to first)
    taxonomies = rec.get("taxonomies") or []
    primary_tax = next((t for t in taxonomies if t.get("primary")), taxonomies[0] if taxonomies else {})
    specialty = primary_tax.get("desc") or ""
    tax_code = primary_tax.get("code") or ""
    license_num = primary_tax.get("license") or ""
    license_state = primary_tax.get("state") or ""

    # Practice location address (fallback to mailing/first)
    addresses = rec.get("addresses") or []
    loc_addr = next((a for a in addresses if a.get("address_purpose") == "LOCATION"), addresses[0] if addresses else {})
    addr_line = ", ".join(
        p for p in [
            (loc_addr.get("address_1") or "").strip(),
            (loc_addr.get("address_2") or "").strip(),
            (loc_addr.get("city") or "").strip(),
            (loc_addr.get("state") or "").strip(),
            (loc_addr.get("postal_code") or "")[:5].strip(),
        ]
        if p
    )
    phone = (loc_addr.get("telephone_number") or "").strip()

    return {
        "npi": str(rec.get("number") or ""),
        "type": enum_type,
        "name": name,
        "status": basic.get("status", ""),
        "enumeration_date": basic.get("enumeration_date", ""),
        "last_updated": basic.get("last_updated", ""),
        "primary_specialty": specialty,
        "taxonomy_code": tax_code,
        "license": f"{license_num} ({license_state})".strip() if license_num else "",
        "location_address": addr_line,
        "phone": phone,
        "all_taxonomies": [
            {
                "code": t.get("code", ""),
                "desc": t.get("desc", ""),
                "primary": bool(t.get("primary", False)),
                "state": t.get("state", ""),
                "license": t.get("license", ""),
            }
            for t in taxonomies
        ],
        "other_names": rec.get("other_names") or [],
        "endpoints": rec.get("endpoints") or [],
    }


def render_markdown(results: list[dict[str, Any]], total_reported: int, detailed: bool = False) -> str:
    """Formats normalized provider records as Markdown table or detailed cards."""
    if not results:
        return "No matching providers found in the CMS NPPES NPI Registry."

    lines = [f"### CMS NPPES NPI Registry Results ({len(results)} shown / {total_reported} returned)", ""]
    if not detailed:
        lines.append("| NPI | Type | Provider / Organization | Primary Specialty | Location | Phone | Status |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
        for r in results:
            name = r["name"].replace("|", "\\|")
            spec = r["primary_specialty"].replace("|", "\\|")
            addr = r["location_address"].replace("|", "\\|")
            lines.append(
                f"| `{r['npi']}` | {r['type']} | {name} | {spec} | {addr} | {r['phone'] or '—'} | {r['status']} |"
            )
    else:
        for r in results:
            lines.append(f"#### {r['name']} (`{r['npi']}` — {r['type']})")
            lines.append(f"- **Status**: {r['status']} (Enumerated: {r['enumeration_date']} | Updated: {r['last_updated']})")
            lines.append(f"- **Primary Specialty**: {r['primary_specialty']} (`{r['taxonomy_code']}`)")
            if r["license"]:
                lines.append(f"- **License**: {r['license']}")
            lines.append(f"- **Practice Address**: {r['location_address'] or 'N/A'}")
            if r["phone"]:
                lines.append(f"- **Phone**: {r['phone']}")
            if len(r["all_taxonomies"]) > 1:
                extra = ", ".join(f"{t['desc']} (`{t['code']}`)" for t in r["all_taxonomies"] if not t["primary"])
                if extra:
                    lines.append(f"- **Additional Taxonomies**: {extra}")
            if r["endpoints"]:
                eps = ", ".join(e.get("endpoint", "") for e in r["endpoints"] if e.get("endpoint"))
                if eps:
                    lines.append(f"- **Endpoints (FHIR/Direct)**: {eps}")
            lines.append("")
    return "\n".join(lines)


def handle_errors(payload: dict[str, Any]) -> bool:
    """Prints any NPPES API errors and returns True if an error occurred."""
    errors = payload.get("Errors")
    if errors:
        print("NPPES API Error:", file=sys.stderr)
        for err in errors:
            field = err.get("field", "")
            desc = err.get("description", str(err))
            print(f"  - [{field}] {desc}" if field else f"  - {desc}", file=sys.stderr)
        return True
    return False


def cmd_npi(args: argparse.Namespace) -> int:
    valid, msg = validate_npi_luhn(args.npi)
    if not valid:
        print(f"Invalid NPI '{args.npi}': {msg}", file=sys.stderr)
        return 2
    payload = query_nppes({"number": args.npi})
    if handle_errors(payload):
        return 1
    raw_results = payload.get("results") or []
    if args.format == "raw-json":
        print(json.dumps(payload, indent=2))
        return 0
    normalized = [extract_provider_summary(r) for r in raw_results]
    if args.format == "json":
        print(json.dumps({"result_count": payload.get("result_count", 0), "results": normalized}, indent=2))
    else:
        print(render_markdown(normalized, payload.get("result_count", len(normalized)), detailed=True))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    valid, msg = validate_npi_luhn(args.npi)
    out: dict[str, Any] = {"npi": args.npi, "luhn_valid": valid, "message": msg}
    if valid and args.verify_live:
        payload = query_nppes({"number": args.npi})
        if handle_errors(payload):
            return 1
        found = payload.get("results") or []
        out["registered_in_nppes"] = len(found) > 0
        if found:
            out["provider"] = extract_provider_summary(found[0])
    print(json.dumps(out, indent=2))
    return 0 if valid else 2


def cmd_search(args: argparse.Namespace) -> int:
    params: dict[str, str] = {}
    if args.number:
        params["number"] = args.number
    if args.enumeration_type:
        et = args.enumeration_type.upper()
        if et in ("1", "INDIVIDUAL", "NPI-1"):
            params["enumeration_type"] = "NPI-1"
        elif et in ("2", "ORG", "ORGANIZATION", "NPI-2"):
            params["enumeration_type"] = "NPI-2"
        else:
            params["enumeration_type"] = args.enumeration_type
    if args.taxonomy:
        params["taxonomy_description"] = args.taxonomy
    if args.name_purpose:
        params["name_purpose"] = args.name_purpose.upper()
    if args.first_name:
        params["first_name"] = args.first_name
    if args.use_first_name_alias is not None:
        params["use_first_name_alias"] = "True" if args.use_first_name_alias else "False"
    if args.last_name:
        params["last_name"] = args.last_name
    if args.org_name:
        params["organization_name"] = args.org_name
    if args.address_purpose:
        params["address_purpose"] = args.address_purpose.upper()
    if args.city:
        params["city"] = args.city
    if args.state:
        params["state"] = args.state.upper()
    if args.postal_code:
        params["postal_code"] = args.postal_code
    if args.country:
        params["country_code"] = args.country.upper()

    if not params:
        print("Error: Provide at least one search filter (e.g., --last-name, --org-name, --specialty, --postal-code).", file=sys.stderr)
        return 2

    limit = max(1, min(200, args.limit))
    skip = max(0, min(1000, args.skip))
    all_raw: list[dict[str, Any]] = []

    if args.all_pages:
        page_skip = skip
        while page_skip <= 1000:
            params["limit"] = str(limit)
            params["skip"] = str(page_skip)
            payload = query_nppes(params)
            if handle_errors(payload):
                return 1
            batch = payload.get("results") or []
            all_raw.extend(batch)
            if len(batch) < limit:
                break
            page_skip += limit
        total_reported = len(all_raw)
    else:
        params["limit"] = str(limit)
        params["skip"] = str(skip)
        payload = query_nppes(params)
        if handle_errors(payload):
            return 1
        all_raw = payload.get("results") or []
        total_reported = payload.get("result_count", len(all_raw))

    if args.format == "raw-json":
        print(json.dumps({"result_count": total_reported, "results": all_raw}, indent=2))
        return 0
    normalized = [extract_provider_summary(r) for r in all_raw]
    if args.format == "json":
        print(json.dumps({"result_count": total_reported, "results": normalized}, indent=2))
    else:
        print(render_markdown(normalized, total_reported, detailed=args.detailed))
    return 0


def cmd_raw(args: argparse.Namespace) -> int:
    params: dict[str, str] = {}
    for pair in args.param or []:
        if "=" not in pair:
            print(f"Invalid --param '{pair}'; expected key=value.", file=sys.stderr)
            return 2
        k, v = pair.split("=", 1)
        params[k.strip()] = v.strip()
    payload = query_nppes(params)
    if handle_errors(payload):
        return 1
    if args.format == "markdown":
        normalized = [extract_provider_summary(r) for r in (payload.get("results") or [])]
        print(render_markdown(normalized, payload.get("result_count", len(normalized)), detailed=args.detailed))
    else:
        print(json.dumps(payload, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Query the CMS NPPES NPI Registry API v2.1 for US medical providers and organizations."
    )
    sub = p.add_subparsers(dest="command", required=True)

    # 1. Exact NPI lookup
    p_npi = sub.add_parser("npi", help="Look up a single provider or organization by exact 10-digit NPI.")
    p_npi.add_argument("npi", help="10-digit NPI number")
    p_npi.add_argument("--format", choices=["markdown", "json", "raw-json"], default="markdown")
    p_npi.set_defaults(func=cmd_npi)

    # 2. Validate NPI check digit (+ optional live check)
    p_val = sub.add_parser("validate", help="Validate a 10-digit NPI check digit (and optionally verify live in NPPES).")
    p_val.add_argument("npi", help="10-digit NPI number")
    p_val.add_argument("--verify-live", action="store_true", help="Also verify registration against live NPPES API")
    p_val.set_defaults(func=cmd_validate)

    # 3. Flexible multi-criteria search
    p_s = sub.add_parser("search", help="Flexible search across all CMS NPPES v2.1 parameters.")
    p_s.add_argument("--number", help="Exact 10-digit NPI number")
    p_s.add_argument("--type", "--enumeration-type", dest="enumeration_type", help="NPI-1 (individual) or NPI-2 (organization)")
    p_s.add_argument("--specialty", "--taxonomy", dest="taxonomy", help="Specialty / taxonomy description (supports * wildcard after 2+ chars)")
    p_s.add_argument("--first-name", help="Individual first name (supports * wildcard)")
    p_s.add_argument("--last-name", help="Individual last name (supports * wildcard)")
    p_s.add_argument("--first-name-alias", dest="use_first_name_alias", action=argparse.BooleanOptionalAction, default=None, help="Include/exclude first-name aliases (default True in API)")
    p_s.add_argument("--org-name", help="Organization name (supports * wildcard)")
    p_s.add_argument("--name-purpose", choices=["AO", "PROVIDER"], help="AO (Authorized Official) or PROVIDER")
    p_s.add_argument("--city", help="City name (supports * wildcard)")
    p_s.add_argument("--state", help="2-letter US state/territory code (must be combined with another filter)")
    p_s.add_argument("--zip", "--postal-code", dest="postal_code", help="5-digit ZIP or wildcard (e.g., 021*)")
    p_s.add_argument("--country", help="2-letter country code (e.g., US)")
    p_s.add_argument("--address-purpose", choices=["LOCATION", "MAILING", "PRIMARY", "SECONDARY"], help="Address purpose filter")
    p_s.add_argument("--limit", type=int, default=10, help="Results per page (1-200, default 10)")
    p_s.add_argument("--skip", type=int, default=0, help="Pagination offset (0-1000, default 0)")
    p_s.add_argument("--all-pages", action="store_true", help="Automatically paginate up to CMS maximum (1,200 results)")
    p_s.add_argument("--detailed", action="store_true", help="Show full multi-line provider cards instead of summary table")
    p_s.add_argument("--format", choices=["markdown", "json", "raw-json"], default="markdown")
    p_s.set_defaults(func=cmd_search)

    # 4. Raw key=value query pass-through
    p_raw = sub.add_parser("raw", help="Pass arbitrary NPPES API v2.1 key=value query parameters.")
    p_raw.add_argument("--param", action="append", required=True, help="Query parameter in key=value form (repeatable)")
    p_raw.add_argument("--detailed", action="store_true")
    p_raw.add_argument("--format", choices=["json", "markdown"], default="json")
    p_raw.set_defaults(func=cmd_raw)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
