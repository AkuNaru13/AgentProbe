# Changelog

## v0.1.3 – Public Website & SEO

- Added Home, Features, Pricing, About and Contact pages with an interactive example trace.
- Shared the AgentProbe mark, persistent dark mode and responsive layouts across the website and dashboard.
- Added reduced-motion support, short transitions and mobile navigation.
- Generated page-specific social previews, canonical URLs, robots.txt and a sitemap.
- Added optional email drafts with a public GitHub Issues fallback.
- Added GitHub Pages builds and browser checks for every website release.

## v0.1.2 – Polish & Dark-Mode

- Added a light/dark toggle with system defaults and a saved preference.
- Added short page and input entrances, card hover lifts and reduced-motion support.
- Improved keyboard focus, contrast, live feedback and accessible validation labels.
- Adjusted the mobile dashboard grid, scenario toolbar and scrolling CSV preview.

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
