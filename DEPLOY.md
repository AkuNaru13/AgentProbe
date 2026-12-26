# Local deployment

## Prerequisites

Use Git, GNU Make, Bash, curl, Python 3.13 and Node.js 22.12+ with npm. The SDK supports Python 3.10+, but use 3.13 for the pinned application dependencies. Node 18 is too old for this Vite version. Install Chrome for the browser smoke check. Docker Engine with Compose v2 is optional. On Windows use Git Bash or MSYS2 with Make.

> **Known limitations**
> Local use only. Docker Compose and remote CI have not been verified on the packaging machine. The archive contains source, not installed dependencies. Initial installation needs access to package registries.

## Quick start

Extract the archive into an empty folder and work from that folder. With Docker run `make up`. Stop with `make down`.

For native use, prepare the environment once in Bash.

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

Stop both services before testing. For native startup use Ctrl+C for Vite, then bring Uvicorn to the foreground with `fg` and press Ctrl+C. In the prepared environment run these checks.

```bash
make lint
make test
bash scripts/local_smoke_test.sh
```

The smoke test uses temporary data and needs ports 8000 and 5173 free. Require exit code 0 and review every item in [CHECKLIST.md](CHECKLIST.md). To rebuild from a clean Git checkout run `make release`. Output goes to `build/`. When Docker is installed the release check creates and removes its own temporary Compose project and volumes.
