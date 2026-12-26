# TraceVouch v0.2.0 — From recorded traces to repeatable tests

Import an agent run, check what happened at each step, and turn the trace into a scenario you can run again. TraceVouch keeps the workflow local and supports both the browser and Python.

## Highlights

- **Review the evidence.** Filter dashboard results by verdict, inspect tool calls on the timeline and compare traces side by side.
- **Catch regressions.** Validate JSON or CSV before saving. Edit scenarios, run them in batches and share them as JSON.
- **Separate workspaces.** Sign in to a personal workspace. Authentication requests are rate limited, sessions expire and logout revokes the session.
- **Run locally.** Start the API and dashboard together with Docker Compose. Workspace pages load on demand and respect reduced-motion preferences.

## Upgrade from v0.1.1

The repository and SDK have new names. Update existing Git remotes to `https://github.com/AkuNaru13/TraceVouch.git`. Back up your SQLite data first and check your database path and volume configuration before switching checkouts.

From the repository root, set a private `API_TOKEN` in your local `.env`, run `make up` and open [the dashboard](http://localhost:5173/dashboard). Keep the services on loopback. SQLite files, exports and backups are unencrypted.

## Install the Python SDK

Use Python 3.10 or later. Download the wheel and install it from its directory. Pip resolves HTTPX 0.27 or later.

```sh
python -m pip install ./tracevouch_sdk-0.2.0-py3-none-any.whl
python -c "from tracevouch_sdk import TraceVouchClient"
```

For a source install, use `python -m pip install ./tracevouch_sdk-0.2.0.tar.gz` instead. Check the downloaded file against `SHA256SUMS` before installation. See the [SDK quickstart](https://github.com/AkuNaru13/TraceVouch/tree/v0.2.0/src/sdk) for authenticated requests.

## Reliability and licensing

The browser checks now wait for trace validation to become available and sign in automatically for Edge demos. Both the API and frontend send content security policies. CI checks dependency licenses and verifies Docker startup.

TraceVouch is MIT-licensed. [Third-party notices](https://github.com/AkuNaru13/TraceVouch/blob/v0.2.0/THIRD_PARTY_NOTICES.md) cover bundled dependencies and fonts.
