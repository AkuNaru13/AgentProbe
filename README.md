# <img src="frontend/src/assets/logo/agentprobe.svg" width="40" alt=""> AgentProbe · v0.2.0

[![CI](https://img.shields.io/github/actions/workflow/status/AkuNaru13/AgentProbe/ci.yml?branch=main&label=CI)](https://github.com/AkuNaru13/AgentProbe/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.13-blue)
[![Docker build and CI](https://img.shields.io/github/actions/workflow/status/AkuNaru13/AgentProbe/ci.yml?branch=main&label=Docker%20build)](https://github.com/AkuNaru13/AgentProbe/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Made with AgentProbe](https://img.shields.io/badge/Made%20with-AgentProbe-0f172a)

[![Backend](https://img.shields.io/github/actions/workflow/status/AkuNaru13/AgentProbe/ci.yml?branch=main&logo=githubactions&label=backend)](https://github.com/AkuNaru13/AgentProbe/actions/workflows/ci.yml)
[![Frontend](https://img.shields.io/github/actions/workflow/status/AkuNaru13/AgentProbe/ci.yml?branch=main&logo=githubactions&label=frontend)](https://github.com/AkuNaru13/AgentProbe/actions/workflows/ci.yml)
[![Integration E2E](https://img.shields.io/github/actions/workflow/status/AkuNaru13/AgentProbe/ci.yml?branch=main&logo=githubactions&label=integration_e2e)](https://github.com/AkuNaru13/AgentProbe/actions/workflows/ci.yml)
[![Coverage](docs/coverage-badge.svg)](scripts/coverage.sh)
[![Docker image size](https://img.shields.io/badge/API_image-47_MB-blue?logo=docker)](Dockerfile)

The job badges share the main workflow status. Open the run for individual results. Coverage and image size are release snapshots.

A rename is planned before wider release. See [contribution instructions](CONTRIBUTING.md).

Test recorded agent actions locally. Run a synthetic order cancellation, inspect the evidence behind a verdict, replay the recorded steps and export JSON or CSV. This independent project shares a working name with another product. Use this checkout.

## Daily trial guide

1. Run `make up` with Docker or use the [native instructions](DEPLOY.md). Open [AgentProbe](http://localhost:5173) and choose **Create local account** to register locally.
2. Record a synthetic run or start with `data/demos/order_cancel.json`. Open **Import trace**, validate the file, clear **Validate only** and save. Use a fresh trace ID for subsequent days.
3. Choose **Create Scenario from Trace**. Drag the step handle or use the arrow buttons to reorder. Save and run the scenario. **Duplicate scenario** creates an unsaved copy for the next comparison.
4. On the dashboard, open a verdict for its rules, then choose **Timeline**. Scrub the timeline and export a PNG on desktop, or swipe between steps on mobile.
5. Stop both services before running `bash scripts/local_smoke_test.sh` each day. This uses temporary data. Note the date, trace ID and unexpected verdicts in your private trial log.

## Trace timeline

Choose **Timeline** to inspect a recording. The page address is `/timeline/<id>`. The first failing step opens automatically. Compare expected and actual values, then select another step, swipe or use the slider. Export PNG saves the visible group of up to ten steps. Press Escape to return.

Depth and motion apply to the interface. Reduced motion keeps the selection highlight without moving panels.

After SDK login, `client.get_scene_data(trace_id="order-cancel")` calls
`GET /traces/{id}/visualize` with the API key and bearer token. Replace
the example ID with a trace in your own workspace. POST remains supported.

## Trace import

Open [Import trace](http://localhost:5173/import), select JSON or CSV and choose a UTF-8 file. **Validate only – don’t save** is on by default. Validate sends data to the local authenticated API. Inspect the masked preview and row errors, then choose one of these actions.

- **Discard preview** clears the selected file and report without deleting saved data.
- **Create Scenario from Trace** opens an unsaved draft. Save explicitly before running it. No trace upload is required.
- Clear the checkbox and select **Save trace** to persist a validated recording. Reusing a trace ID returns a conflict. Validation checks content without querying the database.

Try the [sample JSON](data/demos/order_cancel.json). CSV accepts these five columns in order, with or without the header.

```csv
step_id,agent_name,action,observation,expected_verdict
,Orders,"Check ownership, then report",pass,pass
cancel,Orders,Cancel order,Cancelled,unknown
```

Blank IDs receive UUIDs. Other columns are required. Use unique IDs and pass, fail or unknown. Error numbers count data records starting at one. Invalid rows block saving the entire file. Expectations are stored in metadata and copied to individual draft steps. CSV has no final response. JSON objects or arrays in CSV action and observation cells receive the same key-based masking as JSON traces. Check free text manually before sending. The API caps requests at 1 MiB and normalized traces at 100 KiB.

Authenticated `POST /traces/validate` accepts a trace and returns `valid`, `redacted` and `errors`. For CSV, use `POST /traces/validate?csv=true` with `{"csv_text":"..."}` for additional row counts. The SDK CSV method checks rows offline. It does not upload or enforce the aggregate server limit.

```python
import json
import os
from pathlib import Path
from agentprobe_sdk import AgentProbeClient

client = AgentProbeClient(api_key=os.getenv("API_TOKEN", "dev-secret-token"))
trace = json.loads(Path("data/demos/order_cancel.json").read_text())
print(client.validate_trace(trace)["valid"])
print(client.import_trace_csv(",Orders,Check ownership,pass,pass"))
```

## Interactive scenario editor

Open [Scenarios](http://localhost:5173/scenarios). The toolbar lets you **Run**, **Save**, **Delete**, **Export JSON** and **Import JSON**. Save validates the draft before creating or updating it. Run saves changes first. Delete permanently removes the saved scenario after confirmation. A banner and navigation prompt help prevent losing unsaved edits.

- **Ctrl/Cmd+S** saves. **Ctrl/Cmd+Z** undoes an edit. **Ctrl/Cmd+Shift+Z** or **Ctrl/Cmd+Y** redoes it. History keeps up to 100 edits and resets after saving or changing records.
- Select a step with its radio button and press **Delete** to remove the row. The last row stays in place. Text fields keep their normal Delete behavior.
- Select saved scenarios with the checkboxes and choose **Batch Run** for an ordered summary of up to 500 verdicts. Each saved recording uses the same observation checks as a single run.
- **Export JSON** downloads a saved scenario. **Export selected as JSON** downloads all checked scenarios. Both produce an array with steps. Review free text before sharing.
- **Import from JSON** accepts a JSON array up to 1 MiB. Valid entries get fresh IDs. Duplicate names are skipped, including case and surrounding whitespace variants. Rename a modified export to add a copy. Invalid entries show item and field errors.

Install the current SDK with `pip install ./src/sdk` and set `API_TOKEN` in the client shell to the same value as the API.

```python
import os
from agentprobe_sdk import AgentProbeClient

client = AgentProbeClient(api_key=os.environ["API_TOKEN"])
page = client.list_scenarios(limit=20, offset=0)
if page:
    print(client.get_scenario(page[0]["id"]))
    print(client.run_scenarios([s["id"] for s in page]))
```

For an additional ESLint accessibility pass, install isolated development tools with `npm install --prefix build/a11y --ignore-scripts --no-save eslint@9 eslint-plugin-jsx-a11y @typescript-eslint/parser@8`. Then `make lint` includes the editor check alongside Ruff and Oxlint. Inter is served locally under the [SIL Open Font License](frontend/public/fonts/OFL.txt).

### Importing traces and comparing recordings

After [Compose startup](#quick-start-with-docker-compose), open the following local pages. Set `API_TOKEN` in the ignored root `.env` before starting Compose, then enter the same key under **Custom API key** when signing up or logging in.

- [Scenarios](http://localhost:5173/scenarios) lets you add steps, edit IDs, save, run and delete fixtures. Names are unique after trimming and case folding. Saving persists masked JSON in SQLite. Unsaved drafts stay in memory only.
- [Import trace](http://localhost:5173/import) previews JSON or CSV before saving. See [Trace import](#trace-import).
- [Compare](http://localhost:5173/diff) aligns steps by ID. Identical steps pass, changed values or order fail, and a missing step makes the comparison unknown. Create a draft from changed rows and review it before saving.

Run checks recorded observations without executing actions. An error gives fail. A literal verdict or an observation object with a verdict field supplies the observed result. Other evidence is unknown. Unknown takes priority over fail. The separate matched flag reports whether each observed result agrees with its expectation. Running a draft saved from a comparison checks its observations, not a fresh comparison.

## Quick Start with Docker Compose

Install [Docker with Compose v2](https://docs.docker.com/get-docker/) and start Docker. Docker Engine on Linux is a free option. Check Docker Desktop licensing for your organization.

1. From the checkout root, optionally copy `.env.example` to `.env` and uncomment and change `API_TOKEN`. Compose defaults to the public development key. Keep the services on loopback.
2. Run `make up` or `docker compose up -d`. For a rebuild and startup checks, run `./scripts/dev-setup.sh`. The first dashboard startup installs packages in a named volume.
3. Open [Swagger UI](http://localhost:8000/docs) and [the dashboard](http://localhost:5173). Use **Authorize** in Swagger with the configured key or `dev-secret-token`. Check [health](http://localhost:8000/health) or follow startup with `docker compose logs -f`.
4. Run `make down` or `docker compose down` to stop. Both preserve the database. **`make reset` deletes the Compose volumes, including all stored traces.**

After backend edits run `make build` then `make up`. Frontend edits are mounted directly. With the local Python environment activated, use `make test`, `make lint`, `make audit` or `./scripts/coverage.sh`. Coverage generates an HTML report in `htmlcov/` and a local badge. Live E2E tests use a separate disposable server.

## Docker

Build the API from the repository root. Set a private API_TOKEN in your shell first.

```sh
docker build -t agentprobe:local .
docker run --rm -p 127.0.0.1:8000:8000 -e API_TOKEN -v agentprobe-data:/app/data agentprobe:local
```

The Docker `-e API_TOKEN` flag forwards the environment variable. You can also pass `-e API_TOKEN=your-private-value`. The image fallback `dev-token` is public. Use the same key in the SDK. Visit [health](http://127.0.0.1:8000/health) to check startup. The named volume persists SQLite data. CI builds and tests locally on the runner without publishing an image.

For the live integration test, start Uvicorn with `--env-file .env.test` and no existing API_TOKEN override. Run `pytest tests/e2e/test_integration.py -q` against this disposable server. Default pytest discovery excludes live tests.

## Installation

**Dark mode** — run `npm --prefix frontend run dev` with the API running and use the moon or sun button. The first visit follows the OS theme. The theme persists across visits. Sign-in state lasts for the tab session. Inter loads from the bundled font, even offline. Set `API_TOKEN` on the API server, never in the frontend bundle.

For editable SDK development, run `pip install -e ".[sdk]"` from the checkout root.

Install the [MIT-licensed Python SDK](src/sdk/README.md) from this checkout with `pip install ./src/sdk`. Alternatively, download the wheel from [GitHub Releases](https://github.com/AkuNaru13/AgentProbe/releases/tag/v0.2.0) and run `pip install ./agentprobe_sdk-0.2.0-py3-none-any.whl`. Production PyPI publication is pending.

## Security

Use synthetic data on a trusted machine. Set a private `API_TOKEN` before starting the server and provide the same key to the client. Signed-in sessions expire after one hour and logout revokes the session in SQLite. Database files, backups and exports are unencrypted. Keep HTTP bound to loopback. The mandatory local budget is **₹0**.

Review the [threat model and incident response](SECURITY.md), [security and compliance report](SECURITY_COMPLIANCE_REPORT.md) and [disclaimer](DISCLAIMER.md) before distribution.

- New passwords require at least 8 characters, no whitespace and at most 72 UTF-8 bytes. Registration uses bcrypt cost 12. Login still accepts existing passphrases with spaces.
- SQLite counts API-key-authorized registration and login attempts separately per client IP in fixed 60-second windows. Registration allows 5 attempts and login allows 10. A shared proxy can pool clients under one IP. Wait for the HTTP 429 `Retry-After` interval before retrying.
- API responses deny framing, prevent MIME sniffing and use `strict-origin-when-cross-origin`. The CSP restricts connections and forms to the same origin, blocks objects and permits self-hosted scripts by default. Swagger at `/docs` uses a fresh script nonce and allows its stylesheet from jsDelivr. Swagger assets require network access.
- Run `python scripts/audit.py` and `npm --prefix frontend audit --audit-level=high`. CI reports lower severities and blocks high or critical findings. Unclassified Python findings also block the build.

## Authentication

Send the X-API-KEY header for all trace and scenario requests, including reads and replay. Health and OpenAPI metadata remain public. Missing or incorrect keys return 401. The default dev-secret-token is public and intended only for local development.

Set a private API_TOKEN before starting Uvicorn and restart after changes. For example, use `export API_TOKEN="my-secret"` in Bash or `$env:API_TOKEN="my-secret"` in PowerShell. Replace the example with a random private value and keep it out of Git.

The SDK sends the default automatically. For a custom key use `AgentProbeClient(api_key=os.environ["API_TOKEN"])` with os imported and the variable set in the client shell. Open [Sign up](http://127.0.0.1:5173/signup) to create a local account. The browser keeps the key and one-hour bearer token in tab-scoped session storage, accessible to JavaScript. Log out to revoke that session. A restart invalidates tokens unless you provide a stable random `JWT_SECRET` of at least 32 bytes. Keep the app on loopback.

API-key-only SDK calls use the original shared database. Sign in before uploading to see traces in your personal dashboard.

```python
client.login(email, password)  # or client.signup(email, password) once
try:
    print(client.get_me())
    print(client.list_my_traces(limit=20, offset=0))
    print(client.list_my_scenarios())
finally:
    client.logout()
```

Back up the entire data directory while stopped, including the main database and every user workspace. See [local QA](CHECKLIST.md).

Current incremental spend: ₹0. No paid services or registries are used.

## Windows quickstart

From the project root in PowerShell with Python 3.13 and Node 22, install once.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm --prefix frontend ci --ignore-scripts
.\.venv\Scripts\Activate.ps1
```

Start the API in that shell. If activation is disabled, use the virtual environment's python.exe directly.

```powershell
python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000 --reload --reload-dir src
```

In a second terminal run these commands from the project root.

```powershell
cd frontend
npm run dev
```

Open the [dashboard](http://127.0.0.1:5173/). Choose Order cancellation, Wrong owner or Missing evidence and press Run demo. Each stores a new synthetic trace. Inspect assertions, replay the timeline and download either format. Refresh to include SDK uploads made under the same account. Stop each process with Ctrl+C.

## Test and compare

Run from the root in the activated environment.

```powershell
python -m pytest
ruff check .
npm --prefix frontend run lint
npm --prefix frontend run build
python -m src.cli create-baseline data/demos/order_cancel.json
python -m src.cli list-baselines
python -m src.cli regression order-cancel data/demos/order_cancel.json
```

Create each baseline once. With both servers and Microsoft Edge running or installed as appropriate, run `python scripts/check_ui.py`. It creates three synthetic recordings. For SDK uploads see [examples](src/sdk/README.md).

## Architecture and limits

[Architecture diagram](docs/ARCHITECTURE.md#runtime-diagram)

React and Vite proxy /api to loopback FastAPI. The Python core validates and masks JSON, evaluates ordered rules and stores traces in SQLite. The CLI compares local fixtures without the servers. Replay returns recorded observations and never calls real tools. Production hosting of the built UI needs an equivalent proxy.

The mandatory incremental budget is **₹0** on existing hardware. No model keys, subscriptions, cloud storage or paid hosting are required. Package installation needs registry access. Keep GitHub Actions within available free allowances if enabling it later.

Read [security limitations](docs/SECURITY.md), [API](docs/API_SPECIFICATION.md), [trace format](docs/TRACE_SCHEMA.md), [storage](docs/DATABASE_DESIGN.md) and [milestone status](MASTER_PLAN.md). Earlier planning documents describe longer-term goals.

## Local-use trial

Follow the [daily trial](DAILY_DRIVER.md) and [go/no-go checklist](CHECKLIST.md).
Run the [Bash smoke test](scripts/local_smoke_test.sh) or [PowerShell wrapper](scripts/local_smoke_test.ps1)
with ports 8000 and 5173 free. The servers shut down automatically after testing.
For regular use start the services separately. At `/`, signed-out visitors see
the landing page with local signup. Signed-in users see their dashboard.
No mailing list is required. Sessions last one hour. Logout deletes the active
session ID from SQLite. Every token must match a live session, even after restart.

## Next-phase decision menu

- **A — Public distribution.** GitHub hosts the source and SDK artifacts. Production PyPI and container registry publication require separate approval.
- **B — Extended local trial and UI/UX polish.** Add scenarios, record a synthetic demo, refine motion and document shortcuts and batch runs.
- **C — Security and compliance.** Review third-party notices, investigate remaining security risks and prepare a control evidence pack.
- **D — Maintain local-only use.** Keep the archive for daily testing without publishing or adding dependencies.

## Deploy & SEO

Run these commands from the repository root with Node 22 and npm.

```bash
npm ci --prefix frontend
npm --prefix frontend run dev
```

Open [the local landing page](http://127.0.0.1:5173/) in a signed-out tab.
**Create local account** opens local signup. Start the API before submitting.
The Vite entry uses [the shared HTML template](frontend/public/index.html)
for metadata and a full-height hero that also works with JavaScript off.
The interactive demo runs in the browser. No hosted signup service is required.

```bash
curl http://127.0.0.1:5173/robots.txt
curl http://127.0.0.1:5173/sitemap.xml
```

The root [robots.txt](robots.txt) disallows `/auth`. The local [sitemap](sitemap.xml)
lists home and dashboard. The dashboard still requires login.
Open Graph and Twitter metadata appear in the HTML source before React starts.

### Static hosting

- Run `npm --prefix frontend run build` to build the local app in `frontend/dist`.
  It uses the API for signed-in features. Build it first if building both targets.
- Run `npm run build` from the repository root to create the public site in
  `frontend/dist/site`. Preview it with `npm --prefix frontend run preview -- --mode website`
  and open the printed URL under `/AgentProbe/`.
- Publish only `frontend/dist/site` on a static host at `/AgentProbe/`. For other
  domains or paths, update the base in `frontend/vite.config.ts` and the canonical
  URL in `frontend/scripts/pages.mjs` together. The site build generates one HTML
  file per public page and a public-only sitemap with absolute URLs.
- The optional GitHub Pages workflow uses GitHub Actions as the Pages source.
  Deployment requires the repository variable `AGENTPROBE_PAGES` set to `enabled`.
  Pushes to main also run a Lighthouse check with a minimum score of 80.

On the public site, **Create local account** opens the contact form. Set the public
repository variable `AGENTPROBE_CONTACT_EMAIL` to enable email drafts
(locally, set `VITE_CONTACT_EMAIL` before building). This address is visible
in the bundle. Without an inbox, the form opens a GitHub issue draft. Only
the title is sent to GitHub when the visitor clicks the button. Review it before
posting publicly. No submissions are stored by the site.

## License

Copyright (c) 2026 AkuNaru13. AgentProbe is licensed under the [MIT License](LICENSE). See [third-party notices](THIRD_PARTY_NOTICES.md) for component terms and [asset provenance](ASSET_PROVENANCE.md) for artwork and fonts.
