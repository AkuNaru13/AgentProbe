# Threat model · proposed defaults
Protect local files, credentials, recorded content, availability and verdict integrity. Boundaries run from untrusted suites, SDKs and tool outputs through parser, redactor, evaluator and SQLite to browser, CI and exported files. Trust installed application code and OS account. A hostile same-user process or dishonest producer can defeat local guarantees. No sandbox or proof of real-world authorization is implied.

|Priority and threat|Control and verification|
|---|---|
|Critical · imported instructions or code|JSON only, allowlisted declarative operators, no eval, plugins, shell, pickle, templates or tool execution. Treat prompt instructions as text. Verify zero process/network side effects in fixture mode.|
|Critical · disclosure|Default deny payload capture. Allowlist synthetic fields, mask credential patterns before storage and omit raw exceptions, headers, prompts and tool bodies. Canary scan DB, sidecars, logs, CLI, browser and artifacts. Free text can contain unrecognized secrets. Require review before sharing.|
|High · traversal and SQL injection|Resolve trusted project data root, generate filenames, reject absolute paths, alternate streams, junctions and symlinks. Use bound parameters. Test Windows path cases and collision refusal.|
|High · local API abuse|Bind 127.0.0.1 only on demand. Reject unexpected Host, cross-origin requests and permissive CORS. Exchange single-use launcher secret from fragment for short-lived HttpOnly SameSite=Strict session, clear fragment immediately. Require CSRF header and scoped SDK token. No tokens in logs. Test hostile origins, replay and expired sessions.|
|High · stored script or spreadsheet injection|Render plain escaped text, restrictive self-only CSP, no remote media or active links from traces. Quote CSV and neutralize formula prefixes after whitespace/control characters. Defer HTML. Test exported files independently.|
|High · false pass|Downgrade missing evidence, verify producer provenance and version before baseline promotion. Preserve unknown results. Reject empty suites. Test fabricated completeness claims.|
|High · resource exhaustion|Propose 5 MiB per document, depth 32, 1,000 events, 100 cases, 10 repeats, 30 seconds per demo and 5 minutes per job. Enforce before allocation where possible, cap output and storage, reject archives and regex code. Test boundaries and cancellation.|
|High · supply chain and CI|Review locks, licenses and advisories. No untrusted setup scripts or secrets in fork jobs. Use least privilege and synthetic artifacts only. Verify offline demo on clean install.|

## Retention
Default transient checks. Opt in to project history with 30-day suggested expiry disclosed before saving. Preserve pinned evidence until explicit unpin. Preview dependents and require confirmation before deleting user data. Remove related events, findings and indexes transactionally. Explain that SQLite pages, backups and external exports may survive logical deletion. No secure-erasure promise. Disable telemetry. On exposure stop sharing, identify affected outputs and advise credential rotation.

Review against [OWASP REST guidance](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html) and [CSV injection guidance](https://owasp.org/www-community/attacks/CSV_Injection). Controls require verification before release.
