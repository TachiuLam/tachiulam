#!/usr/bin/env python3
"""Render WakaTime stats into the README section between
<!--START_SECTION:waka--> and <!--END_SECTION:waka-->.

Replaces the anmol098/waka-readme-stats docker action so the whole
pipeline is inspectable: any failure is written to scripts/last-run.log,
which gets committed, so the error is readable in the repo itself.
"""

import json
import os
import re
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://wakatime.com/api/v1"
README = Path("README.md")
LOG = Path("scripts/last-run.log")
SECTION = "waka"
BAR_WIDTH = 26
MAX_LANGS = 5

TOKEN = os.environ.get("WAKATIME_OAUTH_TOKEN", "").strip()
API_KEY = os.environ.get("WAKATIME_API_KEY", "").strip()


def log(msg):
    print(msg)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(msg + "\n")


def api(path, **params):
    """WakaTime dropped api_key auth (403 "API Keys are only for plugins"),
    so a bearer token is required. api_key is kept only as a fallback."""
    token = TOKEN
    url = f"{API}{path}"
    headers = {"User-Agent": "profile-readme/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    else:
        params["api_key"] = API_KEY
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:400]
        raise RuntimeError(f"HTTP {e.code} on {path}: {body}") from None


def human(seconds):
    seconds = int(round(seconds))
    h, rem = divmod(seconds, 3600)
    m = rem // 60
    hs = "hr" if h == 1 else "hrs"
    ms = "min" if m == 1 else "mins"
    if h and m:
        return f"{h} {hs} {m:02d} {ms}"
    if h:
        return f"{h} {hs}"
    return f"{m} {ms}"


def bar(pct):
    filled = int(round(pct / 100 * BAR_WIDTH))
    filled = max(0, min(BAR_WIDTH, filled))
    return "█" * filled + "░" * (BAR_WIDTH - filled)


def render(week, total_seconds):
    langs = week.get("languages") or []
    lines = ["", "**Programming Languages:**", ""]

    if not langs:
        lines += ["_No activity tracked this week._", ""]
    else:
        lines.append("```text")
        for lang in langs[:MAX_LANGS]:
            pct = float(lang.get("percent") or 0)
            lines.append(
                f"{lang['name']:<12}{human(lang['total_seconds']):<15}{bar(pct)}  {pct:5.2f} %"
            )
        lines += ["```", ""]

    if total_seconds:
        lines += [f"**Total Time:** {human(total_seconds)}", ""]

    stamp = datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC")
    lines += [f"*Last Updated on {stamp}*", ""]
    return "\n".join(lines)


def main():
    LOG.write_text("", encoding="utf-8")

    if not TOKEN and not API_KEY:
        log("FAIL: no credentials. Set WAKATIME_OAUTH_TOKEN (preferred) "
            "or WAKATIME_API_KEY as a repo secret.")
        return 1
    log(f"auth: {'oauth token' if TOKEN else 'api key'} present, "
        f"length={len(TOKEN or API_KEY)}")

    try:
        week = api("/users/current/stats/last_7_days")
    except Exception:
        log("FAIL: could not load last_7_days stats")
        log(traceback.format_exc())
        return 1

    data = week.get("data") or {}
    log(f"user={week.get('data', {}).get('username')} langs={len(data.get('languages') or [])}")

    try:
        alltime = api("/users/current/stats/all_time")
        total_seconds = (alltime.get("data") or {}).get("total_seconds") or 0
    except Exception as e:
        log(f"WARN: all_time stats unavailable ({e}); omitting total")
        total_seconds = 0

    block = render(data, total_seconds)

    text = README.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"(<!--START_SECTION:{SECTION}-->)(.*?)(<!--END_SECTION:{SECTION}-->)",
        re.S,
    )
    if not pattern.search(text):
        log(f"FAIL: section markers for '{SECTION}' not found in README.md")
        return 1

    README.write_text(pattern.sub(lambda m: m.group(1) + block + m.group(3), text), encoding="utf-8")
    log("OK: README section updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
