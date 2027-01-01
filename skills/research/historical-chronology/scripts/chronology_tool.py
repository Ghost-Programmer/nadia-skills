#!/usr/bin/env python3
"""
Historical Chronology, Calendar, Inflation, Regnal Date & Citation CLI for Nadia.
100% deterministic offline Python 3.10+ standard library tool (no network or API keys required).
"""

import argparse
import calendar
from datetime import date, timedelta
import json
import re
import sys

WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

# Historical US Consumer Price Index (Base: 1982-84 = 100)
# 1774-1912: Federal Reserve Bank of Minneapolis / Officer & Williamson historical CPI-U linked series
# 1913-2025: US Bureau of Labor Statistics (BLS) CPI-U annual average
# 2026: Projected baseline estimate
US_CPI_BY_YEAR: dict[int, float] = {
    1774: 7.7, 1775: 7.5, 1776: 8.5, 1777: 10.4, 1778: 13.5, 1779: 12.0,
    1780: 13.4, 1781: 10.8, 1782: 11.9, 1783: 10.4, 1784: 10.0, 1785: 9.5,
    1786: 9.3, 1787: 9.1, 1788: 8.7, 1789: 8.6, 1790: 9.0, 1791: 9.2,
    1792: 9.4, 1793: 9.7, 1794: 10.7, 1795: 12.3, 1796: 12.9, 1797: 12.4,
    1798: 12.0, 1799: 12.0, 1800: 12.5, 1801: 12.7, 1802: 10.7, 1803: 11.3,
    1804: 11.8, 1805: 11.7, 1806: 12.2, 1807: 11.5, 1808: 12.5, 1809: 12.3,
    1810: 12.3, 1811: 13.1, 1812: 13.3, 1813: 16.0, 1814: 17.5, 1815: 15.3,
    1816: 14.0, 1817: 13.2, 1818: 12.7, 1819: 12.7, 1820: 11.6, 1821: 11.2,
    1822: 11.6, 1823: 10.4, 1824: 9.6, 1825: 9.8, 1826: 9.8, 1827: 9.9,
    1828: 9.5, 1829: 9.3, 1830: 9.2, 1831: 8.7, 1832: 8.6, 1833: 8.4,
    1834: 8.6, 1835: 8.8, 1836: 9.3, 1837: 9.5, 1838: 9.3, 1839: 9.3,
    1840: 8.6, 1841: 8.7, 1842: 8.1, 1843: 7.4, 1844: 7.5, 1845: 7.6,
    1846: 7.7, 1847: 8.2, 1848: 7.9, 1849: 7.7, 1850: 7.8, 1851: 7.6,
    1852: 7.7, 1853: 7.7, 1854: 8.4, 1855: 8.6, 1856: 8.4, 1857: 8.7,
    1858: 8.2, 1859: 8.3, 1860: 8.3, 1861: 8.8, 1862: 10.1, 1863: 12.5,
    1864: 15.6, 1865: 16.2, 1866: 15.8, 1867: 14.7, 1868: 14.1, 1869: 13.5,
    1870: 13.0, 1871: 12.1, 1872: 12.1, 1873: 11.9, 1874: 11.3, 1875: 10.9,
    1876: 10.6, 1877: 10.4, 1878: 9.9, 1879: 9.9, 1880: 10.1, 1881: 10.1,
    1882: 10.1, 1883: 9.9, 1884: 9.7, 1885: 9.5, 1886: 9.3, 1887: 9.4,
    1888: 9.4, 1889: 9.1, 1890: 9.0, 1891: 9.0, 1892: 9.0, 1893: 8.9,
    1894: 8.5, 1895: 8.3, 1896: 8.3, 1897: 8.2, 1898: 8.2, 1899: 8.2,
    1900: 8.3, 1901: 8.4, 1902: 8.5, 1903: 8.7, 1904: 8.8, 1905: 8.7,
    1906: 8.9, 1907: 9.3, 1908: 9.1, 1909: 9.0, 1910: 9.4, 1911: 9.4,
    1912: 9.6, 1913: 9.9, 1914: 10.0, 1915: 10.1, 1916: 10.9, 1917: 12.8,
    1918: 15.1, 1919: 17.3, 1920: 20.0, 1921: 17.9, 1922: 16.8, 1923: 17.1,
    1924: 17.1, 1925: 17.5, 1926: 17.7, 1927: 17.4, 1928: 17.1, 1929: 17.1,
    1930: 16.7, 1931: 15.2, 1932: 13.7, 1933: 13.0, 1934: 13.4, 1935: 13.7,
    1936: 13.9, 1937: 14.4, 1938: 14.1, 1939: 13.9, 1940: 14.0, 1941: 14.7,
    1942: 16.3, 1943: 17.3, 1944: 17.6, 1945: 18.0, 1946: 19.5, 1947: 22.3,
    1948: 24.1, 1949: 23.8, 1950: 24.1, 1951: 26.0, 1952: 26.5, 1953: 26.7,
    1954: 26.9, 1955: 26.8, 1956: 27.2, 1957: 28.1, 1958: 28.9, 1959: 29.1,
    1960: 29.6, 1961: 29.9, 1962: 30.2, 1963: 30.6, 1964: 31.0, 1965: 31.5,
    1966: 32.4, 1967: 33.4, 1968: 34.8, 1969: 36.7, 1970: 38.8, 1971: 40.5,
    1972: 41.8, 1973: 44.4, 1974: 49.3, 1975: 53.8, 1976: 56.9, 1977: 60.6,
    1978: 65.2, 1979: 72.6, 1980: 82.4, 1981: 90.9, 1982: 96.5, 1983: 99.6,
    1984: 103.9, 1985: 107.6, 1986: 109.6, 1987: 113.6, 1988: 118.3, 1989: 124.0,
    1990: 130.7, 1991: 136.2, 1992: 140.3, 1993: 144.5, 1994: 148.2, 1995: 152.4,
    1996: 156.9, 1997: 160.5, 1998: 163.0, 1999: 166.6, 2000: 172.2, 2001: 177.1,
    2002: 179.9, 2003: 184.0, 2004: 188.9, 2005: 195.3, 2006: 201.6, 2007: 207.3,
    2008: 215.3, 2009: 214.5, 2010: 218.1, 2011: 224.9, 2012: 229.6, 2013: 233.0,
    2014: 236.7, 2015: 237.0, 2016: 240.0, 2017: 245.1, 2018: 251.1, 2019: 255.7,
    2020: 258.8, 2021: 271.0, 2022: 292.7, 2023: 304.7, 2024: 313.7, 2025: 321.9,
    2026: 329.5,
}

# English & British Monarchs (William I 1066 through Charles III)
# Fields: (canonical_name, aliases, house, start_date_iso, end_date_iso_or_None, note)
MONARCHS: list[tuple[str, list[str], str, str, str | None, str]] = [
    ("William I", ["william the conqueror", "william 1"], "Normandy", "1066-12-25", "1087-09-09", "Regnal years counted from coronation on 25 Dec 1066."),
    ("William II", ["william rufus", "william 2"], "Normandy", "1087-09-26", "1100-08-02", "Regnal years counted from coronation on 26 Sep 1087."),
    ("Henry I", ["henry 1", "henry beauclerc"], "Normandy", "1100-08-05", "1135-12-01", "Regnal years counted from coronation on 5 Aug 1100."),
    ("Stephen", ["king stephen"], "Blois", "1135-12-26", "1154-10-25", "Regnal years counted from coronation on 26 Dec 1135."),
    ("Henry II", ["henry 2", "henry plantagenet"], "Plantagenet", "1154-12-19", "1189-07-06", "Regnal years counted from coronation on 19 Dec 1154."),
    ("Richard I", ["richard 1", "richard the lionheart"], "Plantagenet", "1189-09-03", "1199-04-06", "Regnal years counted from coronation on 3 Sep 1189."),
    ("John", ["king john", "john lackland"], "Plantagenet", "1199-05-27", "1216-10-19", "Regnal years historically varied with Ascension Day; approximated from 27 May 1199."),
    ("Henry III", ["henry 3"], "Plantagenet", "1216-10-28", "1272-11-16", "Regnal years counted from coronation on 28 Oct 1216."),
    ("Edward I", ["edward 1", "edward longshanks"], "Plantagenet", "1272-11-20", "1307-07-07", "First monarch whose regnal years began on proclamation/accession (20 Nov 1272)."),
    ("Edward II", ["edward 2"], "Plantagenet", "1307-07-08", "1327-01-20", "Deposed 20 Jan 1327."),
    ("Edward III", ["edward 3"], "Plantagenet", "1327-01-25", "1377-06-21", "From 1340 also styled King of France in some charters."),
    ("Richard II", ["richard 2"], "Plantagenet", "1377-06-22", "1399-09-29", "Deposed 29 Sep 1399."),
    ("Henry IV", ["henry 4", "henry bolingbroke"], "Lancaster", "1399-09-30", "1413-03-20", ""),
    ("Henry V", ["henry 5"], "Lancaster", "1413-03-21", "1422-08-31", ""),
    ("Henry VI", ["henry 6"], "Lancaster", "1422-09-01", "1461-03-04", "First reign 1422-1461; brief restoration 9 Oct 1470 - 11 Apr 1471 (49th year)."),
    ("Edward IV", ["edward 4"], "York", "1461-03-04", "1483-04-09", "Interrupted Oct 1470 - Apr 1471; regnal years continued uninterrupted."),
    ("Edward V", ["edward 5"], "York", "1483-04-09", "1483-06-25", "Reigned 78 days; never crowned."),
    ("Richard III", ["richard 3"], "York", "1483-06-26", "1485-08-22", "Killed at Battle of Bosworth Field."),
    ("Henry VII", ["henry 7", "henry tudor"], "Tudor", "1485-08-22", "1509-04-21", ""),
    ("Henry VIII", ["henry 8"], "Tudor", "1509-04-22", "1547-01-28", ""),
    ("Edward VI", ["edward 6"], "Tudor", "1547-01-28", "1553-07-06", ""),
    ("Jane", ["lady jane grey", "jane grey"], "Tudor", "1553-07-06", "1553-07-19", "Disputed Nine Days' Queen (10-19 Jul 1553)."),
    ("Mary I", ["mary 1", "bloody mary", "mary tudor"], "Tudor", "1553-07-06", "1558-11-17", "From 25 Jul 1554 statutes dated jointly as Philip and Mary (e.g., 1 & 2 Ph. & M.)."),
    ("Elizabeth I", ["elizabeth 1"], "Tudor", "1558-11-17", "1603-03-24", "All dates in Julian Old Style."),
    ("James I", ["james 1", "james vi", "james vi and i"], "Stuart", "1603-03-24", "1625-03-27", "English regnal years from 24 Mar 1603 (Scottish reign as James VI began 24 Jul 1567)."),
    ("Charles I", ["charles 1"], "Stuart", "1625-03-27", "1649-01-30", "Executed 30 Jan 1649; followed by Commonwealth/Interregnum (1649-1660)."),
    ("Charles II", ["charles 2"], "Stuart", "1649-01-30", "1685-02-06", "Restored 29 May 1660 (12 Charles II); legal regnal years backdated to 30 Jan 1649."),
    ("James II", ["james 2", "james vii"], "Stuart", "1685-02-06", "1688-12-11", "Deposed in the Glorious Revolution (Dec 1688)."),
    ("William and Mary", ["william iii and mary ii", "william & mary", "william and mary"], "Stuart / Orange", "1689-02-13", "1694-12-27", "Joint reign until Mary II's death on 28 Dec 1694; William III continued solo as Year 6-14."),
    ("William III", ["william 3", "william of orange"], "Orange", "1689-02-13", "1702-03-08", "Years 1-6 shared with Mary II; solo reign from 28 Dec 1694 (late Year 6) to 8 Mar 1702."),
    ("Anne", ["queen anne"], "Stuart", "1702-03-08", "1714-08-01", "Acts of Union 1707 created Kingdom of Great Britain."),
    ("George I", ["george 1"], "Hanover", "1714-08-01", "1727-06-11", ""),
    ("George II", ["george 2"], "Hanover", "1727-06-11", "1760-10-25", "Calendar Act of 1751 adopted Gregorian calendar on 14 Sep 1752 (26 George II); Year 26 was 11 days shorter."),
    ("George III", ["george 3"], "Hanover", "1760-10-25", "1820-01-29", "Primary monarch for American Revolutionary-era colonial charters and land patents."),
    ("George IV", ["george 4"], "Hanover", "1820-01-29", "1830-06-26", ""),
    ("William IV", ["william 4"], "Hanover", "1830-06-26", "1837-06-20", ""),
    ("Victoria", ["queen victoria"], "Hanover", "1837-06-20", "1901-01-22", ""),
    ("Edward VII", ["edward 7"], "Saxe-Coburg and Gotha", "1901-01-22", "1910-05-06", ""),
    ("George V", ["george 5"], "Windsor", "1910-05-06", "1936-01-20", ""),
    ("Edward VIII", ["edward 8"], "Windsor", "1936-01-20", "1936-12-11", "Abdicated 11 Dec 1936."),
    ("George VI", ["george 6"], "Windsor", "1936-12-11", "1952-02-06", ""),
    ("Elizabeth II", ["elizabeth 2"], "Windsor", "1952-02-06", "2022-09-08", ""),
    ("Charles III", ["charles 3"], "Windsor", "2022-09-08", None, "Current monarch."),
]


def _parse_ymd(date_str: str) -> tuple[int, int, int]:
    m = re.fullmatch(r"(-?\d{1,4})-(\d{1,2})-(\d{1,2})", date_str.strip())
    if not m:
        raise ValueError(f"Invalid date '{date_str}'. Expected YYYY-MM-DD.")
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if not (1 <= mo <= 12):
        raise ValueError(f"Month out of range in '{date_str}'.")
    if not (1 <= d <= 31):
        raise ValueError(f"Day out of range in '{date_str}'.")
    return y, mo, d


def _is_leap(year: int, cal: str) -> bool:
    if cal == "julian":
        return year % 4 == 0
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)


def _validate_calendar_date(y: int, m: int, d: int, cal: str):
    month_days = [31, 29 if _is_leap(y, cal) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if d > month_days[m - 1]:
        raise ValueError(f"Day {d} is invalid for {y:04d}-{m:02d} in the {cal} calendar.")


def gregorian_to_jdn(y: int, m: int, d: int) -> int:
    a = (14 - m) // 12
    y_adj = y + 4800 - a
    m_adj = m + 12 * a - 3
    return d + (153 * m_adj + 2) // 5 + 365 * y_adj + y_adj // 4 - y_adj // 100 + y_adj // 400 - 32045


def julian_to_jdn(y: int, m: int, d: int) -> int:
    a = (14 - m) // 12
    y_adj = y + 4800 - a
    m_adj = m + 12 * a - 3
    return d + (153 * m_adj + 2) // 5 + 365 * y_adj + y_adj // 4 - 32083


def jdn_to_gregorian(jdn: int) -> tuple[int, int, int]:
    a = jdn + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d - 4800 + (m // 10)
    return year, month, day


def jdn_to_julian(jdn: int) -> tuple[int, int, int]:
    c = jdn + 32082
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = d - 4800 + (m // 10)
    return year, month, day


def cmd_calendar(args):
    try:
        y, m, d = _parse_ymd(args.date)
        _validate_calendar_date(y, m, d, args.from_cal)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        sys.exit(1)

    jdn = julian_to_jdn(y, m, d) if args.from_cal == "julian" else gregorian_to_jdn(y, m, d)
    ty, tm, td = jdn_to_julian(jdn) if args.to_cal == "julian" else jdn_to_gregorian(jdn)
    weekday = WEEKDAYS[(jdn + 1) % 7]

    # Compute calendar drift (Gregorian date minus Julian date for same JDN)
    jy, jm, jd = jdn_to_julian(jdn)
    gy, gm, gd = jdn_to_gregorian(jdn)
    drift_days = gregorian_to_jdn(gy, gm, gd) - gregorian_to_jdn(jy, jm, jd) if (jy > 0 and gy > 0) else None
    # More directly: compare same-number calendar date JDN difference
    offset_days = julian_to_jdn(y, m, d) - gregorian_to_jdn(y, m, d)

    double_dating_note = None
    if args.from_cal == "julian" and 1155 <= y <= 1752 and (m < 3 or (m == 3 and d <= 24)):
        prev_year = y - 1
        double_dating_note = (
            f"Old Style double-dating applies in England and British colonies (pre-1752): "
            f"New Year began on March 25 (Lady Day). Contemporary records may write this date as "
            f"{prev_year}/{str(y)[-2:]} (Old Style year {prev_year}, historical/New Style year {y}). "
            f"The British Calendar Act of 1751 moved New Year to Jan 1 starting in 1752 and skipped Sept 3-13, 1752."
        )

    out = {
        "input": {"date": f"{y:04d}-{m:02d}-{d:02d}", "calendar": args.from_cal},
        "output": {"date": f"{ty:04d}-{tm:02d}-{td:02d}", "calendar": args.to_cal},
        "julianDayNumber": jdn,
        "dayOfWeek": weekday,
        "calendarOffsetDays": offset_days,
        "doubleDatingNote": double_dating_note,
    }
    print(json.dumps(out, indent=2))


def _subtract_calendar_age(ev: date, years: int, months: int, days: int) -> date:
    total_months = ev.year * 12 + (ev.month - 1) - (years * 12 + months)
    target_year, zero_month = divmod(total_months, 12)
    target_month = zero_month + 1
    max_day = calendar.monthrange(target_year, target_month)[1]
    intermediate = date(target_year, target_month, min(ev.day, max_day))
    return intermediate - timedelta(days=days)


def _formula_8870(ev: date, years: int, months: int, days: int) -> dict:
    """
    Classic genealogical 8870 tombstone birth-date formula:
      1. Form integer YYYYMMDD from event date and YYMMDD from age.
      2. Subtract age from event date.
      3. If day digits (last 2) exceed 31, subtract 70.
      4. If month digits (middle 2) exceed 12, subtract 8800.
    """
    ev_num = ev.year * 10000 + ev.month * 100 + ev.day
    age_num = years * 10000 + months * 100 + days
    diff = ev_num - age_num
    if diff % 100 > 31 or diff % 100 == 0:
        diff -= 70
    if (diff // 100) % 100 > 12 or (diff // 100) % 100 == 0:
        diff -= 8800
    y = diff // 10000
    m = (diff // 100) % 100
    d = diff % 100
    # Clamp day if 30-day assumption lands on e.g. Feb 30
    valid_str = f"{y:04d}-{m:02d}-{d:02d}"
    note = "Computed via classic 30-day-month genealogical 8870 formula."
    try:
        max_d = calendar.monthrange(y, m)[1]
        if d > max_d:
            note += f" (Raw 8870 day {d} exceeds month length {max_d}; exact calendar math is authoritative.)"
    except Exception:
        pass
    return {"rawDate": valid_str, "note": note}


def cmd_age_calc(args):
    try:
        y, m, d = _parse_ymd(args.event_date)
        ev = date(y, m, d)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        sys.exit(1)

    if args.years < 0 or args.months < 0 or args.days < 0:
        print(json.dumps({"error": "Age components (--years, --months, --days) must be non-negative."}, indent=2))
        sys.exit(1)

    exact_birth = _subtract_calendar_age(ev, args.years, args.months, args.days)
    f8870 = _formula_8870(ev, args.years, args.months, args.days)

    out = {
        "eventDate": ev.isoformat(),
        "eventDayOfWeek": ev.strftime("%A"),
        "statedAge": {"years": args.years, "months": args.months, "days": args.days},
        "exactCalendarBirthDate": exact_birth.isoformat(),
        "exactBirthDayOfWeek": exact_birth.strftime("%A"),
        "formula8870": f8870,
        "notes": (
            "Exact calendar subtraction accounts for actual month lengths and leap years. "
            "Tombstone and census ages frequently vary by 1-2 days depending on whether the "
            "carver used a 30-day month convention (8870 formula) or inclusive day counting."
        ),
    }
    print(json.dumps(out, indent=2))


def cmd_inflation(args):
    min_year = min(US_CPI_BY_YEAR)
    max_year = max(US_CPI_BY_YEAR)
    if args.from_year not in US_CPI_BY_YEAR or args.to_year not in US_CPI_BY_YEAR:
        print(
            json.dumps(
                {
                    "error": f"Years must be between {min_year} and {max_year} (got {args.from_year} -> {args.to_year})."
                },
                indent=2,
            )
        )
        sys.exit(1)

    cpi_from = US_CPI_BY_YEAR[args.from_year]
    cpi_to = US_CPI_BY_YEAR[args.to_year]
    multiplier = cpi_to / cpi_from
    equivalent = args.amount * multiplier
    cumulative_pct = (multiplier - 1.0) * 100.0

    out = {
        "originalAmountUSD": round(args.amount, 2),
        "fromYear": args.from_year,
        "toYear": args.to_year,
        "cpiFrom": cpi_from,
        "cpiTo": cpi_to,
        "purchasingPowerMultiplier": round(multiplier, 4),
        "equivalentAmountUSD": round(equivalent, 2),
        "cumulativeInflationPercent": round(cumulative_pct, 2),
        "methodology": (
            "Based on Federal Reserve Bank of Minneapolis / Officer & Williamson historical US CPI "
            "series (1774-1912) linked to US Bureau of Labor Statistics CPI-U annual averages "
            "(1913-2025, 1982-84=100; 2026 projected baseline)."
        ),
    }
    print(json.dumps(out, indent=2))


def cmd_cite(args):
    style = args.style
    stype = args.source_type
    author = (args.author or "").strip()
    title = (args.title or "").strip()
    repo = (args.repository or "").strip()
    dt = (args.date or "").strip()
    url = (args.url or "").strip()
    details = (args.details or "").strip()

    if style == "chicago":
        if stype == "book":
            fn_parts = [p for p in [author, f"*{title}*", f"({repo}{', ' if repo and dt else ''}{dt})" if (repo or dt) else "", details, url] if p]
            footnote = ", ".join(fn_parts).replace(", (", " (") + "."
            bib_parts = [p for p in [author, f"*{title}*", f"{repo}{', ' if repo and dt else ''}{dt}" if (repo or dt) else "", url] if p]
            bibliography = ". ".join(bib_parts) + "."
        elif stype == "newspaper":
            fn_parts = [p for p in [author, f'"{title},"' if title else "", f"*{repo}*" if repo else "", dt, details, url] if p]
            footnote = ", ".join(fn_parts).replace('",', '",') + "."
            bib_parts = [p for p in [author, f'"{title}."' if title else "", f"*{repo}*" if repo else "", dt, url] if p]
            bibliography = " ".join(bib_parts).strip() + "."
        elif stype == "census":
            fn_parts = [p for p in [title, details, repo, dt, url] if p]
            footnote = ", ".join(fn_parts) + "."
            bib_parts = [p for p in [title, repo, dt, url] if p]
            bibliography = ". ".join(bib_parts) + "."
        else:  # archive
            fn_parts = [p for p in [author, f'"{title}"' if title else "", dt, details, repo, url] if p]
            footnote = ", ".join(fn_parts) + "."
            bib_parts = [p for p in [author, title, repo, details, url] if p]
            bibliography = ". ".join(bib_parts) + "."
        short_note = ", ".join(p for p in [author or repo, f'"{title}"' if stype != "book" else f"*{title}*", details] if p) + "."
    else:  # evidence-explained (Elizabeth Shown Mills style)
        if stype == "census":
            fn_parts = [p for p in [title, details, f"digital image, *{repo}*" if repo else "", f"({url} : accessed {dt})" if (url or dt) else ""] if p]
            footnote = ", ".join(fn_parts).replace(", (", " (") + "."
            bib_parts = [p for p in [title, f"Digital images. *{repo}*" if repo else "", f"{url} : {dt}" if (url or dt) else ""] if p]
            bibliography = ". ".join(bib_parts) + "."
        elif stype == "newspaper":
            fn_parts = [p for p in [author, f'"{title},"' if title else "", f"*{repo}*" if repo else "", dt, details, f"digital image ({url})" if url else ""] if p]
            footnote = ", ".join(fn_parts) + "."
            bib_parts = [p for p in [f"*{repo}*" if repo else "", title, dt, url] if p]
            bibliography = ". ".join(bib_parts) + "."
        elif stype == "archive":
            fn_parts = [p for p in [author, f'"{title}"' if title else "", dt, details, repo, f"({url})" if url else ""] if p]
            footnote = ", ".join(fn_parts).replace(", (", " (") + "."
            bib_parts = [p for p in [repo, title, details, url] if p]
            bibliography = ". ".join(bib_parts) + "."
        else:  # book
            fn_parts = [p for p in [author, f"*{title}*", f"({repo}{': ' if repo and dt else ''}{dt})" if (repo or dt) else "", details, url] if p]
            footnote = ", ".join(fn_parts).replace(", (", " (") + "."
            bib_parts = [p for p in [author, f"*{title}*", f"{repo}: {dt}" if (repo and dt) else (repo or dt), url] if p]
            bibliography = ". ".join(bib_parts) + "."
        short_note = ", ".join(p for p in [title, details, repo] if p) + "."

    # Clean double punctuation
    footnote = re.sub(r"\.\.+", ".", footnote)
    bibliography = re.sub(r"\.\.+", ".", bibliography)
    short_note = re.sub(r"\.\.+", ".", short_note)

    print(
        json.dumps(
            {
                "style": style,
                "sourceType": stype,
                "firstReferenceNote": footnote,
                "shortNote": short_note,
                "bibliography": bibliography,
            },
            indent=2,
        )
    )


def _add_years_safe(d: date, years: int) -> date:
    target_year = d.year + years
    max_day = calendar.monthrange(target_year, d.month)[1]
    return date(target_year, d.month, min(d.day, max_day))


def _find_monarch(query: str):
    q = re.sub(r"\s+", " ", query.strip().lower())
    q_stripped = re.sub(r"^(king|queen)\s+", "", q)
    for entry in MONARCHS:
        name, aliases = entry[0], entry[1]
        if q == name.lower() or q_stripped == name.lower():
            return entry
        if q in aliases or q_stripped in aliases:
            return entry
    # Partial fallback
    for entry in MONARCHS:
        if q_stripped in entry[0].lower():
            return entry
    return None


def cmd_regnal(args):
    entry = _find_monarch(args.monarch)
    if not entry:
        print(
            json.dumps(
                {
                    "error": f"Monarch '{args.monarch}' not found in English/British monarch table (1066-present).",
                    "hint": "Examples: 'William I', 'Edward III', 'Henry VIII', 'Elizabeth I', 'George III', 'Victoria', 'Charles III'",
                },
                indent=2,
            )
        )
        sys.exit(1)

    name, _, house, start_iso, end_iso, note = entry
    start_d = date.fromisoformat(start_iso)
    end_d = date.fromisoformat(end_iso) if end_iso else date.today()

    # Calculate total regnal years
    max_ry = 1
    while _add_years_safe(start_d, max_ry) <= end_d:
        max_ry += 1

    if args.regnal_year is None:
        print(
            json.dumps(
                {
                    "monarch": name,
                    "house": house,
                    "reignStart": start_iso,
                    "reignEnd": end_iso or "present",
                    "totalRegnalYears": max_ry,
                    "calendarNote": "Pre-1752 dates follow Julian Old Style accession dates as recorded in English statutes.",
                    "historicalNote": note or None,
                },
                indent=2,
            )
        )
        return

    ry = args.regnal_year
    if ry < 1 or ry > max_ry:
        print(
            json.dumps(
                {
                    "error": f"Regnal year {ry} is out of range for {name} (valid regnal years: 1 to {max_ry}).",
                    "reignStart": start_iso,
                    "reignEnd": end_iso or "present",
                },
                indent=2,
            )
        )
        sys.exit(1)

    ry_start = _add_years_safe(start_d, ry - 1)
    ry_nominal_end = _add_years_safe(start_d, ry) - timedelta(days=1)
    truncated = False
    if end_iso and ry_nominal_end > end_d:
        ry_end = end_d
        truncated = True
    else:
        ry_end = ry_nominal_end

    print(
        json.dumps(
            {
                "monarch": name,
                "house": house,
                "regnalYear": ry,
                "citationLabel": f"{ry} {name}",
                "startDate": ry_start.isoformat(),
                "endDate": ry_end.isoformat(),
                "truncatedByEndOfReign": truncated,
                "reignStart": start_iso,
                "reignEnd": end_iso or "present",
                "historicalNote": note or None,
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(
        description="Deterministic offline chronology, calendar, age, inflation, regnal year, and citation utilities."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_cal = sub.add_parser("calendar", help="Convert dates between Julian (Old Style) and Gregorian (New Style)")
    p_cal.add_argument("--date", required=True, help="Date in YYYY-MM-DD format")
    p_cal.add_argument("--from", dest="from_cal", required=True, choices=["julian", "gregorian"], help="Source calendar")
    p_cal.add_argument("--to", dest="to_cal", required=True, choices=["julian", "gregorian"], help="Target calendar")
    p_cal.set_defaults(func=cmd_calendar)

    p_age = sub.add_parser("age-calc", help="Compute birth date from death/event date and tombstone/census age")
    p_age.add_argument("--event-date", required=True, help="Death or event date in YYYY-MM-DD format")
    p_age.add_argument("--years", type=int, default=0, help="Age years component")
    p_age.add_argument("--months", type=int, default=0, help="Age months component")
    p_age.add_argument("--days", type=int, default=0, help="Age days component")
    p_age.set_defaults(func=cmd_age_calc)

    p_inf = sub.add_parser("inflation", help="Estimate historical US Dollar purchasing power (1774-2026)")
    p_inf.add_argument("--amount", type=float, required=True, help="Dollar amount in --from-year")
    p_inf.add_argument("--from-year", type=int, required=True, help="Historical starting year (1774-2026)")
    p_inf.add_argument("--to-year", type=int, default=2026, help="Comparison target year (1774-2026, default: 2026)")
    p_inf.set_defaults(func=cmd_inflation)

    p_cite = sub.add_parser("cite", help="Format Chicago or Evidence Explained footnotes and bibliography entries")
    p_cite.add_argument("--style", choices=["chicago", "evidence-explained"], default="chicago", help="Citation style")
    p_cite.add_argument(
        "--type",
        dest="source_type",
        required=True,
        choices=["census", "newspaper", "archive", "book"],
        help="Source type",
    )
    p_cite.add_argument("--author", default="", help="Author, creator, or correspondent")
    p_cite.add_argument("--title", required=True, help="Title of record, article, census schedule, or book")
    p_cite.add_argument("--repository", default="", help="Repository, newspaper name, archive, or publisher")
    p_cite.add_argument("--date", default="", help="Publication, creation, or access date")
    p_cite.add_argument("--url", default="", help="Direct permalink URL")
    p_cite.add_argument("--details", default="", help="Page, sheet, NAID, Record Group, folio, or enumeration district")
    p_cite.set_defaults(func=cmd_cite)

    p_reg = sub.add_parser("regnal", help="Convert English/British monarch regnal years (1066-present) to calendar dates")
    p_reg.add_argument("--monarch", required=True, help="Monarch name (e.g., 'Elizabeth I', 'George III', 'Henry VIII')")
    p_reg.add_argument("--regnal-year", type=int, default=None, help="Optional regnal year number (e.g., 14)")
    p_reg.set_defaults(func=cmd_regnal)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
