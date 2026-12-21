# Changelog

## [0.1.1] - 2024-12-22

- CI verifies authenticated E2E requests, dependency audits and container startup.
- Docker runs the API as a non-root user and retries startup probes.
- SDK packaging supports local wheels and authenticated requests.
- Compose starts the dashboard and API together with persistent trace storage.
- API keys are required for trace and scenario requests. Existing clients must send X-API-KEY.

## v0.1.0 · 2026-12-22
Local preview with deterministic assertions, recorded scenarios, SQLite evidence, SDK, API, replay, baseline CLI, dashboard and downloads. Includes CI configuration and local security tests.

## Foundation · 2026-12-21
Added planning documents, Git foundation, FastAPI health route, Vite status page, Tailwind v4 integration, dependency snapshots and smoke tests.
