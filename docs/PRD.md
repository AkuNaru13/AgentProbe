# Product requirements · proposed MVP
Primary user is a Python tool-agent maintainer gating a prompt change. Secondary users include QA, framework authors, startups, browser-agent developers and platform reviewers with exportable traces. Success means another developer can explain a failure and rerun its check without model access.

|Job|Acceptance criterion|
|---|---|
|Author|Create, edit, tag and round-trip versioned JSON suites with description, task, expected outcome, agent and risk tags, allowed/required/forbidden tools and rules. Invalid fields identify the path.|
|Execute|Select synthetic agent, SDK recording or fixture. Bound repeats, time, steps and bytes. Cancel cleanly. Preserve each attempt and source separately.|
|Evaluate|Support exact text, structured field types and equality, completion, required/forbidden calls and steps, arguments, ordering, retry recovery, duration and step ceilings, configured literal leakage indicators and measurable policy checks. No semantic correctness claims.|
|Investigate|Search history, inspect timeline and rule evidence, compare pinned baseline, turn a finding into a reviewed test. Redaction survives export.|
|Gate|Run locally and in CI. Produce stable JSON, safe CSV, readable summary and distinct outcomes. Show observed counts and distributions only.|

First slice is the three recordings in the [demo](../MASTER_PLAN.md) plus CLI. Full MVP adds SDK, history, viewer, editor and reports. Defer live HTTP dispatch, hosted monitoring, model proxy, AI judges, enterprise identity, billing, multi-tenancy, autonomous changes, distributed tracing infrastructure, complex simulations and broad adapters. No production traffic needed.
