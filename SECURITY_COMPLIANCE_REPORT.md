# TraceVouch security and compliance report

23 December 2026 · Local working tree · Windows and Playwright Chromium headless shell · ₹0 incremental spend

**Local trial passed. Public distribution remains pending.** This is a scoped engineering review of synthetic workflows. It does not establish legal clearance, formal WCAG conformance, SOC 2 compliance or independent penetration testing.

## Security evidence

| Area | Result and scope |
| --- | --- |
| HTTP | Live HEAD /health returned 200, nosniff, DENY, strict-origin-when-cross-origin and no-store. The regression test checked all 11 requested CSP directives. Swagger substitutes a per-response script nonce and allows jsDelivr CSS. |
| Reporting | POST /csp-report already exists. The regression suite checks report filtering, rejection of oversized payloads and file rotation. Logs are local and unauthenticated reports can be forged. |
| Throttling | Isolated TestClient requests succeeded 5 times for registration and 10 times for login. Both returned 429 at second 59 and 200 at second 60 with a controlled clock. SQLite records attempts by client IP and path. |
| Credentials | Registration rejects short or whitespace-containing passwords. The new boundary test accepted 72 UTF-8 bytes, rejected 73 and read cost 12 from the stored bcrypt hash. The one-hour HS256 JWT and SQLite expiry agreed. The same JWT returned 401 after logout. |
| Injection and access | Automated synthetic SQL text round trips, XSS literal rendering, missing API key and altered JWT signature checks passed. The API-key-only workspace is shared. Replace public defaults before use. |
| Static analysis | Bandit returned 1 for one LOW B105 in src/api/auth.py at line 86, the token type label bearer. No high or medium findings. Semgrep auto refused to run with telemetry off. The owner chose local rules. Five repository rules found no matches across 40 files. A limited working-tree pattern scan found no matching private keys or common credential formats. It excluded ignored files and historical revisions. The API and SDK intentionally contain public development defaults. |
| Dependencies | Fresh pip-audit of the 92 pinned requirement records with --no-deps --disable-pip reported zero known vulnerabilities and no skipped records. npm audit reported zero across 227 dependencies. The Python input is pinned without hashes. Neither result covers every possible dependency or future advisory. |

See [SECURITY.md](SECURITY.md) for the STRIDE assessment, data flow, controls and response procedure.

## Privacy and deployment limits

No off-loopback HTTP(S) requests were observed by the browser request listener during the development UI trial. The tested flows included synthetic signup, demo execution, dashboard, import, comparison, editor and timeline. This is not system-wide packet capture. SQLite files, exports, logs and backups are not encrypted by the app. HTTP is local and has no TLS. Use a trusted account, restricted files and disk encryption.

The API key alone does not turn on external services. A custom SDK base URL can transmit credentials and traces to another server. Swagger loads external assets, contact actions can open a mail client or send a title to GitHub, and dependency audits contact registries. FastAPI and Vite dev and preview allow inline styles and restrict scripts to the same origin by default. Tailwind compiles locally. Configure the same headers on any independent static host. Keep the services on loopback.

## Browser and accessibility checks

Playwright and the existing axe-core installation test light and dark layouts at 360, 768 and 1280 CSS pixels. The matrix covers five static pages and five workspace routes, including the execution timeline that replaced the model viewer. Checks cover overflow, contrast, form labels, buttons, links and positive tabindex. A keyboard check moves from email to password and back, verifies focus and a solid 2px outline. Reduced motion must disable the editor entrance. Native labels and button text count as accessible names. Screen reader testing, all possible tab sequences and full WCAG review remain outstanding.

Computed ratios below use the foreground against the matching badge fill. The script also checks page and panel backgrounds. See [W3C contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).

| State | Light | Dark |
| --- | ---: | ---: |
| Pass | 5.90:1 | 8.26:1 |
| Fail | 6.24:1 | 7.69:1 |
| Unknown | 6.55:1 | 8.95:1 |
| Focus, lowest of page and panel | 5.20:1 | 8.02:1 |

The installed Playwright version expected a different Chromium revision. Set TRACEVOUCH_CHROMIUM to the trusted local headless shell executable to override the default browser in the scenario, theme and website checks. This run used installed Chromium shell revision 1243. No browser downloads were needed.

## Licensing and provenance

The root [MIT license](LICENSE) names AkuNaru13. It covers project material subject to ownership. See the [MIT terms](https://opensource.org/license/mit) and [disclaimer](DISCLAIMER.md).

**The dependency set exceeds the MIT, Apache and BSD allowlist.** Installed Python metadata and the frontend lockfile include React Router and Chart.js under MIT, Lucide React under ISC with MIT notices for inherited icons, certifi and Lightning CSS under MPL-2.0, caniuse-lite under CC-BY-4.0 and additional Blue Oak, PSF and other terms. Build-only packages and platform variants in a lockfile may not ship. Inter includes its [OFL notice](frontend/public/fonts/OFL.txt).

**License exceptions documented.** [Third-party notices](THIRD_PARTY_NOTICES.md) includes license texts, attribution and source references. Check each final SDK, application, website and container for applicable notices and source availability before redistribution.

**Asset provenance inventory resolved.** [Asset register](ASSET_PROVENANCE.md) records first additions for all 13 assets. Nine retained files matched the reviewed SHA-256 values. Four unused starter assets were removed. Commit history is evidence of inclusion, not independent clearance of ownership.

## Local header verification

Live curl -I checks on 23 December 2026 after restarting both services. The frontend uses an external same-origin theme script and React Refresh module. The API adds a fresh script nonce and external stylesheet exception only for Swagger.

### http://127.0.0.1:5173/

~~~text
HTTP/1.1 200 OK
Vary: Origin
Content-Type: text/html
Cache-Control: no-cache
Etag: W/"f31-kOsJ3mmkbQZwD1ncaT1EcD7imk8"
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Date: Wed, 23 Dec 2026 20:35:09 GMT
Connection: keep-alive
Keep-Alive: timeout=5
~~~

### http://127.0.0.1:8000/health

~~~text
HTTP/1.1 200 OK
date: Wed, 23 Dec 2026 20:35:09 GMT
server: uvicorn
content-length: 11
content-type: application/json
cache-control: no-cache, no-store
x-content-type-options: nosniff
x-frame-options: DENY
referrer-policy: strict-origin-when-cross-origin
content-security-policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; font-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; report-uri /csp-report;
~~~

## Verification record

- Compliance rerun on 23 December 2026 passed make test (71), make lint and bash scripts/local_smoke_test.sh --themes (exit 0, 72 tests, 30 workspace checks and SQLite backup verification).
- Both frontend builds passed. The site build warned about the separate classic theme script. Verified dist/site/theme.js and its /TraceVouch/theme.js reference. The website passed 30 viewport and contrast checks. Header captures and smoke logs are in build/notice-check/.

- make lint passed Ruff, Oxlint and JSX accessibility checks. make test passed 71 tests including successful auth requests at the rate-limit boundaries.
- The website build and all 30 static checks passed. The smoke command with --themes exited 0 after 72 pytest checks, browser scenarios, 30 workspace checks and SQLite backup verification.
- Recheck evidence is under `build/recheck/`. See `test.log`, `lint.log`, `website.log`, `smoke.stdout.log`, `smoke.stderr.log`, `health.log`, `licenses.json`, `assets.json` and `verification.log`. Static reports are `build/bandit-report.json` and `build/semgrep-report.json`. Semgrep ran only the local rules with metrics and update checks disabled.
- The installed pip-audit rejected --generate-report. Its supported JSON output was used to produce `build/recheck/audit.html` locally. Dependency advisory lookups use public registries. Keep these artifacts out of source control. Docker, Linux and remote CI were outside this run. No publishing or new dependencies.

## Copyright and packaging verification

The root and SDK MIT files match and name AkuNaru13 (2026). Built SDK 0.1.1 locally with python -m build --no-isolation. Verified the license text and MIT metadata in the source archive and the wheel built from it. The production frontend included both Inter fonts and the matching OFL notice. All 47 [notice sections](THIRD_PARTY_NOTICES.md) link to the 14 reference texts.

The local license guard passed 227 frontend lock entries and 92 installed Python requirements. A synthetic unapproved dependency triggered the review message. Run python scripts/check_licenses.py after installing the pinned requirements. The guard checks declared licenses, not authorship or the final contents of a distribution.

Local make test passed 71 tests, make lint passed and the disposable smoke run passed 72 tests and backup verification. Both restored services returned HTTP 200. The CI workflow was parsed locally. No remote workflow, publication or release archive build was performed in this check.

## TraceVouch branding check

Local smoke tests passed with 72 tests, SQLite backup checks and 30 workspace theme and viewport checks. The website passed 30 additional checks. Both production builds and lint passed. The separate classic theme script is present in the site output. The initial branding pass preceded the local SDK and storage migration. No external rename or publication was performed.

## Local project and SDK migration

The checkout now lives at `D:\Projects\TraceVouch`. Use `from tracevouch_sdk import TraceVouchClient`. The source package is `src.tracevouch`. Use the TRACEVOUCH_ environment variable prefix. The Git remote and historical commits were left untouched. Before enabling public links, align the repository, Pages base, CI variables and package destinations. Existing Compose installations need to migrate the old named data volume before switching service names.

Verified all 22 native SQLite files against local backups before restarting services. Local verification passed 71 default tests, 72 tests in the disposable browser smoke run (including the 71), one separate live API smoke test, 30 workspace and 30 website viewport checks, lint, the license guard, both frontend builds and SDK wheel installation. The static site retains the classic theme script. No Docker or remote CI validation was performed during this local migration.
