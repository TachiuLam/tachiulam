# scripts/

## update_wakatime.py

Renders WakaTime stats into the `<!--START_SECTION:waka-->` block of `README.md`.

Replaces `anmol098/waka-readme-stats`, which had failed 318 consecutive runs. Root cause: that action authenticates with WakaTime's legacy `api_key`, but WakaTime now rejects it —

```
HTTP 403: "API Keys are only for plugins, use your personal oauth token instead."
```

### The two WakaTime credentials are not interchangeable

| | Format | Can do |
|---|---|---|
| **API Key** | `waka_<uuid>` | write-only — only lets IDE plugins upload heartbeats |
| **OAuth token** | `waka_tok_...` | read stats, per official docs |

Both live on WakaTime's settings pages, which is why it is easy to copy the wrong
one. Every read endpoint returns `401 Unauthorized` or the `403` above when handed
an API key. The script now detects the `waka_` / `waka_tok_` prefix difference and
fails with an explicit message instead of a bare HTTP error.

### Required secret

1. Open <https://wakatime.com/oauth> (linked from the docs as *"get your OAuth
   token here"* for personal scripts; no OAuth app registration needed)
2. Copy the generated token — it starts with `waka_tok_`
3. Add it to the repo secrets as **`WAKATIME_OAUTH_TOKEN`**

The script also accepts the token in `WAKATIME_API_KEY` (WakaTime still honours a
token passed as the `api_key` parameter), so overwriting that secret works too.

### Configuration

| Env | Default | Meaning |
|---|---|---|
| `DIMENSIONS` | `languages` | comma list of `languages,editors,projects,os` |
| `WAKATIME_USER` | `tachiulam` | fallback username for public stats |

### Behaviour

- Auth: `Authorization: Bearer $WAKATIME_OAUTH_TOKEN`, one retry via `?api_key=` on 401
- Writes `scripts/last-run.log` on every run and the workflow commits it, so failures stay readable in the repo without Actions log access
- No third-party dependencies — stdlib only
- Exits non-zero on failure so the run is marked red
