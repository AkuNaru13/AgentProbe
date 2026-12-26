# Local deployment

## Prerequisites

Use Git, GNU Make, Bash, curl, Python 3.13 and Node.js 22.12+ with npm. The SDK supports Python 3.10+, but use 3.13 for the pinned application dependencies. Node 18 is too old for this Vite version. Install Chrome for the browser smoke check. Docker Engine with Compose v2 is optional. On Windows, use PowerShell for the native commands below or MSYS2 with GNU Make for the Bash commands. Install Edge for the optional Edge smoke check.

> **Known limitations**
> Local use only. The archive contains source, not installed dependencies. Initial installation needs access to package registries.

## Quick start

Extract the archive into an empty folder and work from that folder. With Docker run `make up`. Stop with `make down`.

For native use, install development dependencies too. The frontend lockfile includes axe-core for browser checks. Do not use `--omit=dev`.

### Windows PowerShell

Run from the extracted project root. These commands work without activating the virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd --prefix frontend ci
.\.venv\Scripts\python.exe -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

In a second PowerShell window at the same root, run `npm.cmd --prefix frontend run dev -- --host 127.0.0.1 --port 5173`. Stop both servers with Ctrl+C before verification.

### Bash

```bash
python -m venv .venv
source .venv/bin/activate  # Windows Bash uses source .venv/Scripts/activate
python -m pip install -r requirements.txt
npm --prefix frontend ci
```

Start both services from the activated shell.

```bash
uvicorn src.api.main:app --host 127.0.0.1 --port 8000 &
(cd frontend && npm run dev -- --host 127.0.0.1 --port 5173)
```

Open [TraceVouch](http://localhost:5173), sign up and open the dashboard. Use the same browser hostname throughout. Check [API health](http://127.0.0.1:8000/health). Set a private API_TOKEN before startup and enter the same key at signup.

## Verification

On Windows, run the following from the project root with both servers stopped.

```powershell
.\.venv\Scripts\python.exe -m ruff check .
npm.cmd --prefix frontend run lint
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/local_smoke.py --themes --edge
npm.cmd --prefix frontend run build:site
.\.venv\Scripts\python.exe scripts/check_website.py
```

The extended suite checks contrast, responsive layouts, reduced motion and Edge authentication. Omit `--edge` on machines without Edge. No separate axe-core installation is required.

In Bash, stop both services before testing. For native startup use Ctrl+C for Vite, then bring Uvicorn to the foreground with `fg` and press Ctrl+C. In the prepared environment run these checks.

```bash
make lint
make test
bash scripts/local_smoke_test.sh --themes --edge
npm --prefix frontend run build:site
python scripts/check_website.py
```

The smoke test uses temporary data and needs ports 8000 and 5173 free. Require exit code 0 and review every item in [CHECKLIST.md](CHECKLIST.md). To rebuild from a clean Git checkout run `make release`. Output goes to `build/`. When Docker is installed the release check creates and removes its own temporary Compose project and volumes.
