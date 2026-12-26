# TraceVouch security review

## Scope and data flow

Run on a trusted single-user machine, bound to loopback. Use synthetic traces. Anyone who can read local files or run code as the same OS user is inside this trust boundary. This review does not certify compliance.

```mermaid
graph LR
  U[User] --> B[Browser]
  B -->|HTTP localhost| V[Vite]
  V -->|API proxy| A[FastAPI]
  S[Local SDK] -->|HTTP loopback| A
  A -->|JWT and API response headers| B
  A -->|Accounts and sessions| D[(Shared SQLite)]
  A -->|Signed-in traces| W[(Per-user SQLite)]
  A -->|API key only| D
  B -->|API CSP violation| A
  A -->|Filtered events| L[Rotating local logs]
```

## STRIDE threat model

| STRIDE concern | Control | Residual risk or operator action |
| --- | --- | --- |
| Spoofing | API key, bcrypt cost 12, signed one-hour JWT with server-side session checks | Replace the public development token. Protect the browser tab and JWT secret. |
| Tampering | Bound SQL values, validated requests, signature verification | A local filesystem writer can change the database. Protect backups. |
| Repudiation | Local CSP events and session records | Logs are neither tamper-proof nor a complete audit trail. |
| Information disclosure | Trace redaction, separate user databases, no-store responses | SQLite files are unencrypted. Use OS file permissions and disk encryption. No TLS is configured. Keep HTTP on loopback. |
| Denial of service | Per-IP SQLite limits of 5 registrations and 10 logins per minute, bounded request bodies | Shared proxies pool limits. The public reporting endpoint can receive forged events. |
| Elevation of privilege | JWT identity selects a workspace. Logout revokes the session. | API-key-only calls can access shared legacy data. Do not use this model for public multi-tenancy. |

## Controls matrix

| Area | Implemented control | Operator check or limitation |
| --- | --- | --- |
| Authentication bypass | Protected routes require an API key. Signed-in routes also check an HS256 JWT and an active SQLite session. | Set a private `API_TOKEN` before startup. Revoke sessions on logout. The public fallback provides no meaningful protection against local callers. |
| Passwords and sessions | bcrypt cost 12, minimum 8 characters, no whitespace, 72 UTF-8 bytes maximum for registration. One-hour token and session expiry. | Browser credentials live in session storage. A script executing in that origin can read them. |
| Rate limiting | SQLite tracks attempts per client IP and endpoint in 60-second windows. Register 5, login 10, then 429. | Shared proxies may pool callers. Restarting the API does not clear persisted counters. |
| SQL injection and XSS | SQL parameters keep data separate from statements. React renders imported strings as text. | Retest both paths when introducing query builders or HTML renderers. |
| Data leakage | Redaction and workspace isolation reduce exposure. | SQLite, exports and backups are plaintext. Restrict file access and use encrypted storage. |
| Transport | Default HTTP on loopback only, with origin and host checks. | No TLS. Do not expose the server to a network. |
| CSP and logging | API security headers, local report receiver, filtered rotating logs. | No complete audit trail. Keep access logs private. See policy exceptions below. |

## Browser controls and reporting

Authenticated writes use explicit headers. Browsers do not attach the bearer token as a cookie, reducing conventional CSRF exposure. API origin and content-type checks add protection. XSS could still read tab storage. Render imported actions as text.

FastAPI sets CSP, framing, MIME and referrer headers. FastAPI and Vite dev and preview allow same-origin scripts and inline styles. Tailwind compiles locally. Swagger uses a nonce and external assets. Independent static hosts must set the frontend response headers documented in SECURITY_COMPLIANCE_REPORT.md.

The API sends `report-uri /csp-report`. The unauthenticated receiver accepts JSON and application/csp-report up to 16 KiB. It keeps a timestamp and allowlisted directive and blocking categories. It discards URLs, script samples and policy contents. Treat these as untrusted hints. The single-process logger rotates `logs/csp.log` at 256 KiB with three backups. Container logs here are ephemeral.

## Local review procedure

Create an isolated environment with `python -m venv build/security-tools`. Install `requirements-security.txt` with that environment's Python. Run `make security-scan` from the checkout. The script uses Bandit and five local Semgrep rules for dynamic code, HTML insertion, deserialization, SQL construction and JWT verification. Metrics are disabled. This is a targeted review. It does not run remote auto-configuration.

Run `make test`, then `bash scripts/local_smoke_test.sh --themes` with the app stopped. Run `python scripts/audit.py` and `npm --prefix frontend audit --audit-level=high` to refresh dependency checks. CI retains audit JSON for seven days. Advisory checks contact public services and cover the application dependency files, excluding the separate scanner environment.

## Pen-test summary and regression evidence

These are scoped local defensive checks with synthetic data. They do not constitute an independent penetration test. See the [security and compliance report](SECURITY_COMPLIANCE_REPORT.md) for the latest run. The following observations include historical manual checks.

- SQL-like text including a UNION fragment round-tripped without SQLite errors or changes to a second trace.
- Chrome displayed a synthetic script tag as literal action text. No dialog or script element appeared.
- Twenty same-client registration requests produced one success, four duplicate responses and fifteen HTTP 429 responses.
- A valid session reached /auth/me. Changing one signature byte produced HTTP 401.
- Chrome blocked a synthetic inline script under the live API policy and submitted a report. Separate tests verified rotation and exclusion of private fields.
- Bandit reported one low B105 finding on the token type label `bearer`. This is a protocol label. Semgrep reported no matches across 39 files. Neither dependency audit reported known vulnerabilities.

## Incident response

1. Stop the services and isolate the host. Avoid deleting volumes or overwriting affected files.
2. Preserve the SQLite databases, sidecar files and logs in restricted local storage. Record the time, affected accounts and revision. Keep evidence out of Git and public issue trackers.
3. From a trusted environment rotate API_TOKEN and JWT_SECRET, revoke affected sessions and reset affected credentials. Review exports and backups for exposed data.
4. Fix the cause and restore only verified clean data. Repeat the scans and smoke checks before restarting on loopback.
5. Document scope, corrective actions and any required notifications with the owner. Report suspected defects privately to the maintainer with a minimal synthetic reproduction.
