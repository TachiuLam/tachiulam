#!/usr/bin/env python3
"""Render WakaTime stats into the section between
<!--START_SECTION:waka--> and <!--END_SECTION:waka-->.

Replaces the anmol098/waka-readme-stats docker action so the whole pipeline
is inspectable: every run writes scripts/last-run.log, which the workflow
commits back, so errors are readable in the repo without Actions access.

Environment:
    WAKATIME_OAUTH_TOKEN   personal OAuth token from https://wakatime.com/oauth
                           (preferred; API keys are write-only and cannot read)
    WAKATIME_API_KEY       legacy fallback, only works if it holds a token
    DIMENSIONS             comma list of: languages,editors,projects,os
    WAKATIME_USER          fallback username for public stats (no-auth mode)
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
BAR_WIDTH = 24

DIM_KEYS = {
    "languages": ("languages", "Programming Languages", 6),
    "editors": ("editors", "Editors", 4),
    "projects": ("projects", "Projects", 5),
    "os": ("operating_systems", "Operating System", 3),
}

TOKEN = os.environ.get("WAKATIME_OAUTH_TOKEN", "").strip()
API_KEY = os.environ.get("WAKATIME_API_KEY", "").strip()
USER = os.environ.get("WAKATIME_USER", "tachiulam").strip()
DIMENSIONS = [
    d.strip().lower()
    for d in os.environ.get("DIMENSIONS", "languages").split(",")
    if d.strip()
]


def log(msg):
    print(msg)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(msg + "\n")


def credential():
    """Pick a usable secret. WakaTime's write-only API key is rejected on every
    read endpoint, so a token is the only thing that can actually work."""
    token = TOKEN or API_KEY
    if not token:
        raise RuntimeError(
            "no credential: set WAKATIME_OAUTH_TOKEN. "
            "Get a personal token at https://wakatime.com/oauth"
        )

    # Both formats start with waka_, but only OAuth tokens carry waka_tok_.
    if token.startswith("waka_") and not token.startswith("waka_tok_"):
        raise RuntimeError(
            f"'{token[:9]}...' is a WakaTime API Key, which is write-only and "
            "can only send coding activity from IDE plugins — every read call "
            "returns 403/401. Get an OAuth token at https://wakatime.com/oauth "
            "and store that instead."
        )
    return token


def request(path, **params):
    token = credential()
    url = f"{API}{path}"
    headers = {
        "User-Agent": "profile-readme/1.0",
        # OAuth tokens work both as a bearer header and as the api_key arg;
        # the header is tried first.
        "Authorization": f"Bearer {token}",
    }
    if params:
        url += "?" + urllib.parse.urlencode(params)

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        if e.code == 401 and token != API_KEY:
            # Retry once via the api_key arg, which some token types require.
            sep = "&" if "?" in url else "?"
            req = urllib.request.Request(f"{url}{sep}api_key={token}", headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    return json.load(resp)
            except urllib.error.HTTPError as e2:
                body = e2.read().decode("utf-8", "replace")[:300]
                raise RuntimeError(f"HTTP {e2.code} on {path}: {body}") from None
        raise RuntimeError(f"HTTP {e.code} on {path}: {body}") from None


def human(seconds):
    seconds = int(round(seconds or 0))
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
    filled = max(0, min(BAR_WIDTH, int(round(pct / 100 * BAR_WIDTH))))
    return "█" * filled + "░" * (BAR_WIDTH - filled)


def block(title, items, limit):
    items = items[:limit]
    lines = [f"**{title}:**", "", "```text"]
    width = max(len(str(i.get("name", ""))) for i in items) + 2
    width = min(width, 26)
    for item in items:
        name = str(item.get("name", ""))[: width - 1]
        pct = float(item.get("percent") or 0)
        lines.append(
            f"{name:<{width}}{human(item.get('total_seconds')):<16}"
            f"{bar(pct)}  {pct:5.2f} %"
        )
    lines += ["```", ""]
    return lines


def render(stats, total_seconds):
    lines = [""]
    empty = True
    for dim in DIMENSIONS:
        key, title, limit = DIM_KEYS[dim]
        items = stats.get(key) or []
        if not items:
            continue
        empty = False
        lines += block(title, items, limit)

    if empty:
        lines += ["_No coding activity tracked in this range._", ""]

    if total_seconds:
        lines += [f"**Total Time:** {human(total_seconds)}", ""]

    stamp = datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC")
    lines += [f"*Last Updated on {stamp}*", ""]
    return "\n".join(lines)


def main():
    LOG.write_text("", encoding="utf-8")
    log(f"dims={','.join(DIMENSIONS)} user={USER}")

    try:
        credential()
        log("credential accepted, calling api")
        week = request("/users/current/stats/last_7_days")
    except Exception:
        log("FAIL: could not load last_7_days stats")
        log(traceback.format_exc())
        return 1

    stats = week.get("data") or {}
    visible = stats.get("is_language_usage_visible")
    log(
        f"user={stats.get('username')} range={(stats.get('range'))} "
        f"langs={len(stats.get('languages') or [])} visible={visible}"
    )

    total_seconds = 0
    try:
        alltime = request("/users/current/stats/all_time")
        total_seconds = (alltime.get("data") or {}).get("total_seconds") or 0
    except Exception as e:
        log(f"WARN: all_time unavailable ({e}); omitting total")

    text = README.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"(<!--START_SECTION:{SECTION}-->)(.*?)(<!--END_SECTION:{SECTION}-->)", re.S
    )
    if not pattern.search(text):
        log(f"FAIL: section markers for '{SECTION}' not found in README.md")
        return 1

    block_md = render(stats, total_seconds)
    README.write_text(
        pattern.sub(lambda m: m.group(1) + block_md + m.group(3), text),
        encoding="utf-8",
    )
    log("OK: README section updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
