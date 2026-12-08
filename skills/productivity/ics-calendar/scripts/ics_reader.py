#!/usr/bin/env python3
"""
ICS / iCalendar (RFC 5545) Feed Reader for Nadia.

Fetches any ICS calendar feed URL (http://, https://, webcal://, webcals://) or local
.ics file using only the Python 3 standard library. Requires no configuration — works
with as little as the feed URL.

Default behavior prints the raw ICS calendar stream directly to stdout.
Use --format json (with optional --start, --end, --query, --limit) for structured events.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zlib
from datetime import datetime, timedelta, timezone
from typing import Any


USER_AGENT = "NADIA-ICS-Calendar-Reader/1.0"


def normalize_url(raw: str) -> str:
    url = raw.strip()
    lower = url.lower()
    if lower.startswith("webcal://"):
        return "https://" + url[len("webcal://"):]
    if lower.startswith("webcals://"):
        return "https://" + url[len("webcals://"):]
    return url


def fetch_ics_stream(source: str, timeout: int = 20) -> str:
    normalized = normalize_url(source)
    lower = normalized.lower()

    if lower.startswith("http://") or lower.startswith("https://"):
        req = urllib.request.Request(
            normalized,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/calendar, text/plain, */*",
                "Accept-Encoding": "gzip, deflate",
            },
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_bytes = resp.read()
            encoding = (resp.headers.get("Content-Encoding") or "").lower()
            if "gzip" in encoding:
                raw_bytes = gzip.decompress(raw_bytes)
            elif "deflate" in encoding:
                raw_bytes = zlib.decompress(raw_bytes)
            charset = resp.headers.get_content_charset() or "utf-8"
            return raw_bytes.decode(charset, errors="replace")

    # Local file fallback
    path = normalized
    if lower.startswith("file:///"):
        path = normalized[len("file:///"):]
    elif lower.startswith("file://"):
        path = normalized[len("file://"):]
    if not os.path.isfile(path):
        raise FileNotFoundError(f"ICS file not found: {path}")
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def unescape_ics_text(text: str) -> str:
    if not text:
        return ""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            nxt = text[i + 1]
            i += 2
            if nxt in ("n", "N"):
                out.append("\n")
            elif nxt in (",", ";", "\\"):
                out.append(nxt)
            else:
                out.append(nxt)
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def parse_content_line(line: str) -> tuple[str, dict[str, str], str] | None:
    in_quotes = False
    colon_idx = -1
    for i, ch in enumerate(line):
        if ch == '"':
            in_quotes = not in_quotes
        elif ch == ":" and not in_quotes:
            colon_idx = i
            break
    if colon_idx <= 0:
        return None

    left = line[:colon_idx]
    value = line[colon_idx + 1:]

    parts: list[str] = []
    cur: list[str] = []
    in_quotes = False
    for ch in left:
        if ch == '"':
            in_quotes = not in_quotes
            cur.append(ch)
        elif ch == ";" and not in_quotes:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))

    name = parts[0].strip().upper()
    params: dict[str, str] = {}
    for seg in parts[1:]:
        if "=" in seg:
            pk, pv = seg.split("=", 1)
            pv = pv.strip()
            if len(pv) >= 2 and pv[0] == '"' and pv[-1] == '"':
                pv = pv[1:-1]
            params[pk.strip().upper()] = pv
    return name, params, value


def parse_ics_datetime(raw: str | None, params: dict[str, str]) -> tuple[str | None, bool]:
    if not raw or not raw.strip():
        return None, False
    val = raw.strip()
    is_date = params.get("VALUE", "").upper() == "DATE" or (len(val) == 8 and val.isdigit())
    if is_date:
        try:
            dt = datetime.strptime(val[:8], "%Y%m%d")
            return dt.strftime("%Y-%m-%d"), True
        except ValueError:
            return val, True

    if val.endswith(("Z", "z")):
        try:
            dt = datetime.strptime(val[:-1], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc)
            return dt.isoformat(), False
        except ValueError:
            return val, False

    try:
        dt = datetime.strptime(val, "%Y%m%dT%H%M%S")
        tzid = params.get("TZID", "")
        return (f"{dt.isoformat()} ({tzid})" if tzid else dt.isoformat()), False
    except ValueError:
        return val, False


def parse_ics_events(raw_ics: str) -> dict[str, Any]:
    unfolded = raw_ics.replace("\r\n", "\n").replace("\r", "\n")
    unfolded = re.sub(r"\n[ \t]", "", unfolded)

    cal_name = ""
    cal_tz = ""
    events: list[dict[str, Any]] = []
    in_event = False
    nested_depth = 0
    current: dict[str, Any] = {}

    for line in unfolded.split("\n"):
        if not line:
            continue
        upper = line.strip().upper()
        if upper == "BEGIN:VEVENT":
            in_event = True
            nested_depth = 0
            current = {
                "uid": "",
                "summary": "",
                "description": "",
                "location": "",
                "status": "",
                "url": "",
                "organizer": "",
                "attendees": [],
                "categories": [],
                "start": None,
                "end": None,
                "allDay": False,
                "rrule": "",
            }
            continue
        if upper == "END:VEVENT":
            if in_event:
                events.append(current)
            in_event = False
            nested_depth = 0
            continue

        if in_event:
            if upper.startswith("BEGIN:"):
                nested_depth += 1
                continue
            if upper.startswith("END:"):
                if nested_depth > 0:
                    nested_depth -= 1
                continue
            if nested_depth > 0:
                continue

        parsed = parse_content_line(line)
        if not parsed:
            continue
        name, params, val = parsed

        if not in_event:
            if name == "X-WR-CALNAME":
                cal_name = unescape_ics_text(val)
            elif name == "X-WR-TIMEZONE":
                cal_tz = unescape_ics_text(val)
            continue

        if name == "UID":
            current["uid"] = val.strip()
        elif name == "SUMMARY":
            current["summary"] = unescape_ics_text(val)
        elif name == "DESCRIPTION":
            current["description"] = unescape_ics_text(val)
        elif name == "LOCATION":
            current["location"] = unescape_ics_text(val)
        elif name == "STATUS":
            current["status"] = val.strip()
        elif name == "URL":
            current["url"] = val.strip()
        elif name == "RRULE":
            current["rrule"] = val.strip()
        elif name == "ORGANIZER":
            addr = re.sub(r"(?i)^mailto:", "", val.strip())
            cn = params.get("CN", "")
            current["organizer"] = f"{cn} <{addr}>" if cn and addr and cn.lower() != addr.lower() else (cn or addr)
        elif name == "ATTENDEE":
            addr = re.sub(r"(?i)^mailto:", "", val.strip())
            cn = params.get("CN", "")
            person = f"{cn} <{addr}>" if cn and addr and cn.lower() != addr.lower() else (cn or addr)
            if person:
                current["attendees"].append(person)
        elif name == "CATEGORIES":
            for cat in val.split(","):
                c = unescape_ics_text(cat).strip()
                if c:
                    current["categories"].append(c)
        elif name == "DTSTART":
            dt_str, all_day = parse_ics_datetime(val, params)
            current["start"] = dt_str
            current["allDay"] = all_day
        elif name == "DTEND":
            dt_str, _ = parse_ics_datetime(val, params)
            current["end"] = dt_str

    return {
        "status": "OK",
        "calendarName": cal_name,
        "timezone": cal_tz,
        "count": len(events),
        "events": events,
    }


def filter_events(
    data: dict[str, Any],
    start: str | None = None,
    end: str | None = None,
    query: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    events = data.get("events", [])
    q_lower = query.strip().lower() if query else None
    filtered: list[dict[str, Any]] = []

    for ev in events:
        ev_start = (ev.get("start") or "")[:10]
        if start and ev_start and ev_start < start[:10]:
            continue
        if end and ev_start and ev_start > end[:10]:
            continue
        if q_lower:
            haystack = " ".join(
                [
                    ev.get("summary", ""),
                    ev.get("description", ""),
                    ev.get("location", ""),
                    ev.get("organizer", ""),
                    " ".join(ev.get("categories", [])),
                ]
            ).lower()
            if q_lower not in haystack:
                continue
        filtered.append(ev)

    filtered.sort(key=lambda e: e.get("start") or "")
    if limit and limit > 0:
        filtered = filtered[:limit]

    result = dict(data)
    result["count"] = len(filtered)
    result["events"] = filtered
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read an ICS / iCalendar feed URL and return the ICS stream (or parsed JSON)."
    )
    parser.add_argument(
        "url",
        help="ICS calendar feed URL (https://, http://, webcal://) or local .ics file path.",
    )
    parser.add_argument(
        "--format",
        choices=("raw", "json"),
        default="raw",
        help="Output format: 'raw' returns the ICS stream (default), 'json' returns parsed events.",
    )
    parser.add_argument("--start", default=None, help="Optional start date filter (YYYY-MM-DD, json mode).")
    parser.add_argument("--end", default=None, help="Optional end date filter (YYYY-MM-DD, json mode).")
    parser.add_argument("--query", default=None, help="Optional keyword filter (json mode).")
    parser.add_argument("--limit", type=int, default=None, help="Optional max events to return (json mode).")
    parser.add_argument("--timeout", type=int, default=20, help="HTTP timeout in seconds (default 20).")

    args = parser.parse_args(argv)

    try:
        stream = fetch_ics_stream(args.url, timeout=max(1, args.timeout))
    except urllib.error.HTTPError as exc:
        print(f"ERROR: HTTP {exc.code} fetching ICS feed: {exc.reason}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"ERROR: Failed to read ICS feed: {exc}", file=sys.stderr)
        return 1

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    if args.format == "json":
        parsed = parse_ics_events(stream)
        filtered = filter_events(parsed, start=args.start, end=args.end, query=args.query, limit=args.limit)
        print(json.dumps(filtered, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(stream)
        if stream and not stream.endswith("\n"):
            sys.stdout.write("\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
