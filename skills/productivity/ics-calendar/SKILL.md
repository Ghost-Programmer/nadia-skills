---
name: ics-calendar
description: Reads any ICS / iCalendar (RFC 5545) feed URL (http://, https://, webcal://) or local .ics file using Python and returns the ICS stream (or parsed JSON events) with zero preconfiguration required.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: "1.0"
  category: productivity
  display-name: ICSCalendarSkill
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# ICS Calendar Feed Reader Skill

This skill reads any RFC 5545 ICS / iCalendar feed (`https://`, `http://`, `webcal://`, `webcals://`, or local `.ics` file) using a self-contained Python 3 standard-library script and returns the ICS stream (or optionally parsed JSON events).

**No configuration or API keys are required** — it works with as little as the feed URL.

---

## Setup Instructions

- **Python 3.10+ Runtime** on system `PATH` (uses Python standard library only; no `pip` packages required).
- Script location: `~/.nadia/skills/productivity/ics-calendar/scripts/ics_reader.py`.

---

## 1. Core Operational Workflows

### 1.1 Read the Raw ICS Stream (Minimal — URL Only)

Pass just the feed URL to fetch and return the raw ICS calendar stream (`webcal://` is automatically converted to `https://`):

```bash
python ~/.nadia/skills/productivity/ics-calendar/scripts/ics_reader.py "https://example.com/calendar.ics"
```

```bash
python ~/.nadia/skills/productivity/ics-calendar/scripts/ics_reader.py "webcal://example.com/team.ics"
```

### 1.2 Return Parsed JSON Events (Optional Filtering)

For large feeds or when filtering by date range / keyword, pass `--format json`:

```bash
python ~/.nadia/skills/productivity/ics-calendar/scripts/ics_reader.py "https://example.com/calendar.ics" --format json
```

With optional date range, keyword search, and result limit:

```bash
python ~/.nadia/skills/productivity/ics-calendar/scripts/ics_reader.py "https://example.com/calendar.ics" --format json --start 2026-12-01 --end 2026-12-31 --query "review" --limit 25
```

---

## 2. Guidelines for AI Agents

1. When the user supplies an `.ics` or `webcal://` URL (or local `.ics` file path), call `executeSessionCommand` with `ics_reader.py "<url>"` immediately — do not ask for any configuration.
2. Use the default raw stream mode when you need the full ICS stream, or `--format json` when summarizing or filtering large feeds.
3. Present calendar summaries chronologically with event summary, date/time (or all-day), and location when present.
