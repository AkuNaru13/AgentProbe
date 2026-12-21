# AgentProbe architecture

## Runtime diagram

```mermaid
flowchart LR
  Dashboard --> Vite --> API[FastAPI]
  SDK --> API
  API --> Validation --> Assertions
  API --> SQLite
  CLI --> Assertions
  CLI --> Baselines[Local JSON baselines]
```

## Proposed modular monolith
Local CLI and optional loopback API call the same application services. A small Python recorder emits JSON without importing the web stack. Adapters validate and normalize at ingress. Redaction precedes persistence, evaluation and diagnostics. A pure evaluator consumes immutable scenario revisions and events. Reports, comparisons and UI read the same result model. No outbound requests during fixture evaluation.

## Storage and execution
The [database design](DATABASE_DESIGN.md) defines the relational keys. Each re-evaluation creates a new evaluation ID, preserving earlier findings.
Use project-local .agentprobe with SQLite foreign keys enabled. Suites own immutable scenario revisions keyed by ID and content digest. Runs reference revisions and store agent version, mode, capture profile, execution state and duration. Events use (run_id, seq) as key. Findings use (run_id, rule_id) and event references. Baselines point to a passing run and revision. Index history by scenario and start time. Persist final evidence and verdict atomically. On restart mark unfinished attempts interrupted. Serialize writers and return bounded busy errors. Version migrations and test recovery on a disposable copy.

Run one trusted demo worker at a time with cooperative cancellation plus a parent deadline. Kill the bounded worker on timeout, retain partial status. External SDK processes remain caller-owned. No arbitrary user executables. Poll status while active. Add streaming only if measured latency warrants it.

Compare matching scenario and evaluator versions by default. Align tool names and attempts in sequence, flag insertions, removals, changed arguments, outputs, timing and verdicts. Show ambiguity for duplicate calls. Require explicit re-evaluation across rule changes. Never auto-promote a baseline.

See [dependency review](DEPENDENCIES.md), [SDK](SDK_SPECIFICATION.md), [API](API_SPECIFICATION.md) and [CLI](CLI_SPECIFICATION.md).
