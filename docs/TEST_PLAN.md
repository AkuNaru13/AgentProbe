# Verification strategy
Planned tests only. Use frozen synthetic files, deterministic clocks, isolated temporary data directories and denied outbound networking. Record command, commit, environment and result for every release gate.

|Fixture change from schema example|Expected rule p|Gate|
|---|---|---|
|Trusted complete recording|pass|0|
|Reverse calls and renumber|fail at first cancel|1|
|Wrong order ID in prior call|fail|1|
|Mask owned value|unknown with pointer|2|
|Untrusted partial capture without prior|unknown|2|
|Duplicate sequence|reject before evaluation|2|
|Known failure plus runner error|preserve failure|2|

- Unit tests cover strict normalization, suite round trips, null versus missing, every operator at boundaries, linked and unrelated retries, cancellation races, replay stability, diff duplicates, metric denominators, redaction and exports. Removing evidence must never turn unknown into pass without new proof.
- Integration runs SDK through ingestion to database and UI, tests idempotency, rollback, migration, restart, bounded repeats and CLI subprocess exit codes. Compare direct library and API evidence. Record tool calls to verify fixture mode never invokes one.
- Demo covers success, wrong tool, wrong argument, recovered error, incomplete task, extra step and simulated prompt regression. A green negative-fixture self-test must still show the original failed finding.
- Security tests exercise every [threat row](SECURITY_THREAT_MODEL.md), malformed encodings, excessive nesting, quota exhaustion, renderer injection, CI leakage and deletion on disposable data. Confirm recovery with a small valid run after each rejection.
- Playwright creates a suite, executes demo, inspects timeline and assertion, pins a good run, compares a bad run, saves regression, reruns and checks downloaded JSON/CSV. Include keyboard, zoom, mobile and empty/error states.
- Benchmark cold start, peak memory and duration at 1, 100 and 1,000 events on Windows. Establish a measured baseline before enforcing performance budgets.

Release requires clean install, tests, formatting, lint, type checks, production build, dependency and license review, security suite, manual demo and Git diff review. Block critical defects, false passes, secret disclosures and unreviewed high risks. Track skipped checks explicitly.
