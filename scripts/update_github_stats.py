#!/usr/bin/env python3
"""Generate a compact one-row GitHub profile stats SVG from public APIs.

The output is replaced only after both API responses have been validated, so a
transient upstream failure never destroys the last working dashboard image.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import time
import urllib.error
import urllib.request

USER = "MohanVamsi237"
USER_API = f"https://api.github.com/users/{USER}"
CONTRIBUTIONS_API = f"https://github-contributions-api.jogruber.de/v4/{USER}"  # default: all available years
OUTPUT = pathlib.Path("assets/github-stats.svg")


def get_json(url: str):
    last_error = None
    for attempt in range(3):
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "MohanVamsi-GitHub-Profile/1.0",
                "Accept": "application/vnd.github+json, application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                if response.status != 200:
                    raise RuntimeError(f"HTTP {response.status} for {url}")
                return json.load(response)
        except Exception as exc:  # retry transient DNS, timeout, and HTTP errors
            last_error = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Could not fetch {url}: {last_error}")


def normalize_days(payload):
    raw = payload.get("contributions")
    if isinstance(raw, dict):
        rows = [{"date": date, "count": count} for date, count in raw.items()]
    elif isinstance(raw, list):
        rows = raw
    else:
        raise ValueError("Contribution API response has no contributions array/object")

    result = {}
    for row in rows:
        date = str(row.get("date", ""))[:10]
        count = int(row.get("count", 0) or 0)
        if len(date) == 10:
            dt.date.fromisoformat(date)
            result[date] = max(0, count)
    if not result:
        raise ValueError("Contribution API returned an empty calendar")
    return result


def streak_metrics(days):
    today = dt.date.today()
    year_start = today - dt.timedelta(days=364)
    chronological = sorted((dt.date.fromisoformat(date), count) for date, count in days.items())
    chronological = [(date, count) for date, count in chronological if date <= today]

    # Contribution total is rolling 365 days; maximum streak scans all years
    # returned by the API, not merely the latest year.
    total_365 = sum(count for date, count in chronological if year_start <= date <= today)
    longest = run = 0
    previous_date = None
    for date, count in chronological:
        if previous_date is not None and date != previous_date + dt.timedelta(days=1):
            run = 0
        if count > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
        previous_date = date

    # Today's empty square does not break the active streak until the day ends.
    by_date = dict(chronological)
    current = 0
    cursor = today if by_date.get(today, 0) > 0 else today - dt.timedelta(days=1)
    while by_date.get(cursor, 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)
    return total_365, current, longest


def make_svg(repositories, contributions, current, longest):
    cards = [
        ("PUBLIC REPOSITORIES", repositories, "REPOS", "#38bdf8"),
        ("CONTRIBUTIONS · 365 DAYS", contributions, "ACTIVITY", "#60a5fa"),
        ("CURRENT STREAK", current, "DAYS", "#38bdf8"),
        ("MAX STREAK · ALL TIME", longest, "DAYS", "#a78bfa"),
    ]
    chunks = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1040 166" role="img" aria-labelledby="title desc">',
        '<title id="title">GitHub activity statistics</title>',
        '<desc id="desc">One row showing public repositories, contributions in the last 365 days, current streak and maximum streak.</desc>',
        '<defs>',
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0b1730"/><stop offset="1" stop-color="#11152d"/></linearGradient>',
        '<linearGradient id="flame" x1="0" y1="1" x2="1" y2="0"><stop stop-color="#2563eb"/><stop offset=".52" stop-color="#38bdf8"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>',
        '<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="4" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
        '</defs>',
        '<rect x="1" y="1" width="1038" height="164" rx="18" fill="#070d1b" stroke="#263b62"/>',
    ]
    for index, (label, value, suffix, accent) in enumerate(cards):
        x = 12 + index * 256
        chunks.append(f'<rect x="{x}" y="12" width="244" height="142" rx="13" fill="url(#bg)" stroke="#203456"/>')
        chunks.append(f'<rect x="{x + 16}" y="28" width="3" height="30" rx="1.5" fill="{accent}"/>')
        chunks.append(f'<text x="{x + 29}" y="47" fill="#a9bddc" font-family="Inter,Arial,sans-serif" font-size="11" font-weight="700" letter-spacing="1.1">{html.escape(label)}</text>')
        value_x = x + 19
        if index == 2:
            # Smooth blue flame animation is embedded in the streak card itself.
            chunks.append(
                f'<g transform="translate({x + 176} 66)" filter="url(#glow)">'
                '<path d="M22 1C26 16 42 23 40 42c-1 16-10 27-22 28C5 70-3 58 1 43c2-10 9-16 13-25 1 11 4 15 8 19C25 25 25 14 22 1Z" fill="url(#flame)" opacity=".82">'
                '<animateTransform attributeName="transform" type="scale" values="1 1;1.06 .94;1 1" dur="1.8s" repeatCount="indefinite"/>'
                '<animate attributeName="opacity" values=".72;1;.72" dur="1.8s" repeatCount="indefinite"/>'
                '</path><path d="M22 36c5 8 10 11 8 20-1 6-5 10-10 10-7 0-11-5-9-12 1-5 5-9 8-13 0 5 2 8 3 9 2-5 2-9 0-14Z" fill="#e0f2fe" opacity=".9"><animate attributeName="opacity" values=".65;1;.65" dur="1.25s" repeatCount="indefinite"/></path></g>'
            )
        elif index == 3:
            chunks.append(
                f'<g transform="translate({x + 178} 66) scale(.78)" filter="url(#glow)">'
                '<path d="M22 1C26 16 42 23 40 42c-1 16-10 27-22 28C5 70-3 58 1 43c2-10 9-16 13-25 1 11 4 15 8 19C25 25 25 14 22 1Z" fill="url(#flame)" opacity=".78">'
                '<animateTransform attributeName="transform" type="scale" values="1 1;1.05 .95;1 1" dur="2s" repeatCount="indefinite"/>'
                '</path></g>'
            )
        value_text = f'{int(value):,}' if isinstance(value, int) else html.escape(str(value))
        chunks.append(f'<text x="{value_x}" y="105" fill="#f4f8ff" font-family="Inter,Arial,sans-serif" font-size="39" font-weight="750">{value_text}</text>')
        chunks.append(f'<text x="{value_x + 2}" y="129" fill="#7892b9" font-family="Inter,Arial,sans-serif" font-size="10" font-weight="700" letter-spacing="1.5">{suffix}</text>')
    chunks.append('</svg>')
    return ''.join(chunks)


def main():
    user = get_json(USER_API)
    if not isinstance(user.get("public_repos"), int):
        raise ValueError("GitHub user response did not include public_repos")
    contributions_payload = get_json(CONTRIBUTIONS_API)
    days = normalize_days(contributions_payload)
    total, current, longest = streak_metrics(days)
    svg = make_svg(user["public_repos"], total, current, longest)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUTPUT.with_suffix(".svg.tmp")
    temp.write_text(svg, encoding="utf-8")
    temp.replace(OUTPUT)
    print(f"Updated {OUTPUT}: repos={user['public_repos']}, contributions={total}, current={current}, max={longest}")


if __name__ == "__main__":
    main()
