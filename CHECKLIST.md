# AgentProbe local QA

Verified on Windows with Python 3.13, Node 26 and Chrome. Results apply to local builds.

- [x] Sign up, sign in, reload, sign out and reject revoked, expired and disabled sessions.
- [x] Require an active JWT for dashboard data. Verify separate users and legacy API-key-only storage.
- [x] Search and filter trace cards, open details and run a scenario.
- [x] Check JSON dry-run and save, CSV validation, errors and scenario drafts.
- [x] Render the desktop WebGL canvas and switch to an SVG carousel on mobile.
- [x] Check CSP, nosniff, frame, referrer, cache and rate-limit headers. Inspect /health with curl.
- [x] Run make lint and make test (66 tests). The live suite passed 67 including E2E.
- [x] Check 30 workspace combinations for contrast, button names and overflow, plus 30 static website checks.
- [x] Audit npm and Python requirements. No known vulnerabilities reported.
- [x] Measure production builds with Lighthouse 13.9.1 on loopback.
- [x] Back up temporary account and workspace databases with SQLite and verify integrity.
- [ ] Start Docker Compose on a Docker-equipped host. Docker was unavailable here.
- [ ] Verify backend, frontend and integration_e2e on GitHub. Local-only work has no remote run.
- [x] Incremental spend ₹0. No paid services, uploaded packages or published images.

## Step 18 landing page and SEO

- [x] Verify the hero, early access and source metadata on / and /index.html, including a mobile check without JavaScript.
- [x] Fetch robots.txt and sitemap.xml locally. Keep authenticated routes out of the public build sitemap.
- [x] Pass make lint, make test (64 tests), both production builds, website checks and local smoke (65 tests).
- Local only. Remote CI and deployment were not run. Vite still warns about the lazy trajectory chunk.

## Step 17 trajectory viewer

- [x] Verified a signed-in viewer with pass, fail and unknown steps. Checked SDK GET, legacy POST, missing JWT and cross-account denial.
- [x] Verified desktop WebGL at 769 and 1280 pixels, static previews at 360 and 768 pixels, zoom, reset, pause, reduced motion, pagination and Escape.
- [x] Exercised an eleven-step recording. Chrome counted 982 triangles on the ten-step page.
- [x] Built the production app and checked both palettes with axe-core for contrast and button names. These checks cover selected states, not full accessibility conformance.

Lighthouse measured the signed-in production viewer using a synthetic three-step
trace (656 triangles). The desktop preset scored 100 with 0.66 s LCP, zero CLS
and 13 ms total blocking time. With 4× CPU slowdown and 1.64 Mbps simulated
throughput, the desktop viewport scored 69 with 2.61 s LCP, zero CLS and
331 ms blocking time. Both reports are local lab snapshots under ignored
`build/lighthouse-3d*.json`. No new packages or paid services were added.

## Step 16 branding

- [x] Chrome decoded the 32×32 SVG favicon and verified the Apple touch link. No physical iOS device was tested.
- [x] Verified About and Contact at both extensionless and standalone HTML URLs at 360 and 1280 pixels. Inter loaded locally at 400, 500 and 600.
- [x] Both production builds, lint, 63 default tests and 64 live tests passed. The separate Three.js chunk still triggers Vite’s size warning.
- [x] The dashboard illustration uses synthetic examples. GitHub issue drafts require visitor action. No external messages were sent.

Docker was unavailable and CI was deferred for local-only work. No new dependencies or spending.

## Reproduce

Activate the project virtual environment and install requirements.txt, frontend packages
with npm ci --prefix frontend, and Chrome. Keep ports 8000 and 5173 free.

```bash
make lint
make test
bash scripts/local_smoke_test.sh
```

The wrapper starts loopback servers, uses .env.test and temporary databases,
runs pytest and Playwright, and closes the processes on exit. On Windows,
`./scripts/local_smoke_test.ps1` runs the same check. Browser captures remain
in ignored build/dashboard.png and build/trajectory.png. To add theme checks,
install axe-core with npm install --prefix build/contrast --ignore-scripts --no-save axe-core@4.11.0
and append --themes. JSX lint uses the isolated tools documented in the Makefile.

## Performance snapshot

| Page | Performance | LCP | CLS | Total blocking time |
| --- | ---: | ---: | ---: | ---: |
| Local home | 100 | 0.91 s | 0 | 33 ms |
| Signed-in dashboard with a demo | 100 | 1.40 s | 0 | 0 ms |

These are local lab readings. FID needs real user input and was not measured.
Lighthouse JSON stays under ignored build/. The home entry JS and CSS total about
106 KB gzipped. The local home page transferred 178 KB in total. Dashboard readings used the same browser session after signing in. The 67 KB Latin font subset has a full Inter fallback.
The separate 129 KB gzipped Three.js chunk exceeds the 500 KB uncompressed
Vite warning threshold and loads only for the desktop trajectory. The viewer
draws up to ten steps per page, with geometry adjusted to stay below 1,000 triangles.

## Local security and recovery

Stop both services and copy data/agentprobe.db together with data/agentprobe-*.db
to private storage. For Compose back up the named data volume. Restore the
complete set while stopped. The main DB holds accounts, session records and
legacy data. User files are named by server-generated UUID. Keep both the
databases and the signing key private. Personal workspaces start empty.

Use only a trusted, local browser. The tab stores credentials in sessionStorage.
The API applies strict CSP with a Swagger-specific exception for its UI.
No internal administrator interface exists. CSV parsing stays on the server
using the standard Python CSV reader. React escapes displayed trace values.
Do not expose the development server publicly.

## Added free tooling

- bcrypt and PyJWT for password verification and session tokens.
- React Router, Three.js r128 and its type declarations for navigation and rendering.
- Lucide React for the separate marketing site.
- Lighthouse, FontTools and Brotli used locally for measurements and font subsetting.
- Existing Playwright and axe-core for browser checks. No new hosted services.

## Step 19 security review

- [x] ✅ CSP applied across API routes, including errors. Swagger uses a per-response script nonce and allows jsDelivr styles.
- [x] ✅ Per-IP registration and login limits of 5 and 10 per minute. Verified HTTP 429, retry interval and window reset.
- [x] ✅ Registration requires 8 or more characters, no whitespace and at most 72 UTF-8 bytes. Verified bcrypt cost 12 in source.
- [x] ✅ pip-audit reported no known vulnerabilities and npm audit reported zero vulnerabilities.
- [x] ✅ Verified nosniff, DENY and strict-origin-when-cross-origin with curl HEAD and API tests.

**Local security gate — Go.** Lint and frontend build passed. The local suite passed 66 tests. The live smoke run passed 67 tests and exited 0. No new dependencies or spend.

## Go/No-Go

**Go** requires every checkbox above to pass and the [smoke test](scripts/local_smoke_test.sh) to exit 0.
**No-Go** applies immediately if authentication, dashboard access or security headers fail.
An unchecked item is unverified and blocks release approval.

**Public release — No-Go.** The native local trial can proceed.
Docker Compose remains unverified and this work is local only. No tag or publication was made.

### Next steps

Follow the [daily trial](DAILY_DRIVER.md). Reproduce and fix any failure before repeating QA.
Verify Compose on a Docker-equipped machine. Run remote CI only after the owner authorizes a push.
Reassess release readiness when all checks have passed.

## UI/UX polish

### Interface motion and trace timeline

- [x] Checked pointer tilt and workspace navigation with normal and reduced motion using local Chrome captures. Removed a second page entrance after native transitions. Both frontend builds, lint, 30 website checks and 18 workspace fixture checks passed. These captures do not measure frame rate.
- [x] Reviewed stronger dashboard and editor depth in local Chrome with synthetic data. Hover transforms disabled under reduced motion. Frontend lint, build and 12 light/dark viewport checks passed. Frame rate was not measured.
- [x] Verified labelled scenario, CSV and JSON uploads and explicit validation readiness in two consecutive disposable smoke runs (70 tests each, SQLite backups verified). Standalone pytest passed 69 tests. Lint and both frontend builds passed.
- [x] Measured the signed-in dashboard on localhost:5173 with one synthetic trace. Production preview scored 100 with 1.60 s LCP and 22 ms TBT. Vite development scored 82 with 2.57 s LCP and 575 ms TBT. Single runs, local changes only. Remote CI remains unverified.
- [x] Rechecked the disabled-to-enabled Validate transition with the labelled JSON input. Two Windows smoke runs passed on reused ports, including SQLite backups. All 69 standalone tests, lint and production build passed. Production preview measured Home 99 (2.11 s LCP) and Dashboard 100 (1.53 s LCP, 0 ms TBT). Linux signal handling and remote CI remain unverified.

- [x] Replaced the WebGL scene with an interactive step list and evidence panel. The timeline now uses /timeline/<id>. Earlier WebGL checks describe the previous version.
- [x] Verified populated Chrome fixtures at 360, 768 and 1280 pixels across both themes for the dashboard, scenario editor and timeline. Checked button names, contrast, page width, PNG export and motion with reduced motion on and off.
- [x] Production app build, lint and 69 offline tests passed. The full disposable live suite was not rerun to avoid interrupting the active local trial.

- [x] Reviewed the tool-call example and signup copy. Verified both production builds, lint, 69 offline tests, 30 static-site checks and six dashboard checks with synthetic data at 360, 768 and 1280 pixels in both themes.
- [x] Reran `bash scripts/local_smoke_test.sh --themes` after the UI changes. All 70 tests passed, along with browser scenarios, 3-D rendering, 30 workspace contrast and viewport checks, reduced motion, theme persistence and SQLite backup verification. The drag test centers both handles to avoid browser auto-scroll.

- [x] Landing copy, signup and two-minute illustrated GIF using synthetic data.
- [x] Toast notifications and loading placeholders for trace cards.
- [x] Drag to reorder, move by keyboard, duplicate as draft and count words.
- [x] Timeline, PNG download and mobile SVG swipes.
- [x] JSX accessibility lint and axe contrast/button-name checks at 360, 768 and 1280 pixels in both themes. This is a scoped check, not a full accessibility certification.

Native trial checks only. Multi-day usage and Docker remain unverified.

## Security, accessibility and licensing review — 23 December 2026

See [review scope and evidence](SECURITY_COMPLIANCE_REPORT.md). These results apply to the current working tree, separately from historical milestones.

- [x] ✅ 71 standalone tests, lint and 72 smoke-suite tests passed. SQLite backups verified.
- [x] ✅ Dependency audits reported zero known vulnerabilities. Bandit found one low protocol-label warning. Semgrep found zero matches with the five approved local rules and telemetry disabled.
- [x] ✅ API headers and 11 CSP directives, rate limits and resets, password boundaries, bcrypt cost, JWT expiry, signature rejection and revocation passed.
- [x] ✅ 60 Chromium combinations passed for overflow, contrast and accessible names. Login keyboard focus and editor reduced motion passed.
- [x] ✅ MIT text, security guide, disclaimer, crawler files, acknowledgements and README verified.
- [x] ✅ Rechecked 92 Python records and 227 frontend dependencies. Captured hashes and Git history for 13 assets under `build/recheck/`.
- [x] ✅ No unexpected credential patterns detected in the scoped source review. Replace public development defaults.
- [x] Documented additional licenses and bundled attribution in THIRD_PARTY_NOTICES.md. Check each final distribution separately.
- [x] Recorded all 13 assets in ASSET_PROVENANCE.md and removed four unused assets. Public distribution pending.

## Step 20 local distribution

- [x] ✅ Built the source archive with make release and extracted into an empty directory.
- [ ] ❌ Docker unavailable. Could not start both services with make up. Native browser testing reached the dashboard.
- [x] ✅ Extracted smoke suite exited 0 with 67 tests, browser scenarios and SQLite backup verification. Lint and all 66 offline tests passed.
- [x] ✅ curl HEAD on /health verified CSP, nosniff, frame and referrer headers.
- [x] ✅ Step 19 pip-audit and npm audit reported no vulnerabilities. Dependency files are unchanged.
- [x] ✅ Confirmed the MIT license at the archive root.

**Final decision — No-Go for full release sign-off.** Native local use passed. On a Docker-equipped host, extract into a clean directory, run make up, check /health and sign in at http://localhost:5173, then run make down. Remote CI remains unverified pending approval to push. See [DEPLOY.md](DEPLOY.md).
