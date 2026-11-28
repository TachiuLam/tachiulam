# scripts/

## update_wakatime.py

Renders WakaTime stats into the `<!--START_SECTION:waka-->` block of `README.md`.

Replaces `anmol098/waka-readme-stats`, which had failed 318 consecutive runs. Root cause: that action authenticates with WakaTime's legacy `api_key`, but WakaTime now rejects it —

```
HTTP 403: "API Keys are only for plugins, use your personal oauth token instead."
```

### Required secret

WakaTime API keys are **write-only** (for editor plugins). Anything that *reads* stats needs an OAuth token.

1. Open <https://wakatime.com/settings/api-key>
2. Copy the **OAuth token** shown there (no app registration needed for personal use)
3. Add it to the repo secrets as **`WAKATIME_OAUTH_TOKEN`**

   *(Alternatively overwrite the existing `WAKATIME_API_KEY` secret with the token — the script falls back to the `api_key` parameter, which WakaTime still accepts for OAuth tokens.)*

### Behaviour

- Auth: `Authorization: Bearer $WAKATIME_OAUTH_TOKEN`, falling back to `?api_key=` 
- Writes `scripts/last-run.log` on every run and the workflow commits it, so failures stay readable in the repo without Actions log access
- No third-party dependencies — stdlib only
- Exits non-zero on failure so the run is marked red
