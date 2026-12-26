# SQLite v0.1.0

The first connection creates data/tracevouch.db relative to the checkout. Foreign keys are enabled per connection. All payloads are serialized JSON. Keys matching the documented redaction policy are masked before writes.

|Table|Key|Contents|
|---|---|---|
|traces|id TEXT PRIMARY KEY|payload JSON NOT NULL contains the recording without steps|
|steps|trace_id TEXT and position INTEGER composite primary key|payload JSON NOT NULL contains a single step in zero-based order|
|trace_results|id INTEGER PRIMARY KEY|trace_id TEXT and payload JSON NOT NULL store each evaluation|

Both child trace_id references cascade on trace deletion. The trace and steps commit atomically. Duplicate trace IDs are rejected. Findings append separately, with highest result ID shown in the dashboard. No automatic expiration or deletion API. Local baseline files under data/baselines are separate, exclusive-create JSON documents keyed by trace ID. Comparisons ignore ingestion timestamps, compare ordered step IDs and fields, and check final_response.
