# ADR 0001 · Proposed · offline evaluation core
The target workflow must survive loss of network and dashboard. Use one Python library, a versioned JSON boundary and SQLite history. Start with fixture checks and CLI. Add the API only when the viewer needs it.

An observability server would provide richer distributed capture at a setup cost. A pytest-only plugin would simplify Python integration but bind non-Python producers to a test framework. Retain pytest as a possible integration. Revisit storage if concurrent writers become a measured bottleneck. This choice cannot guarantee trace truth or sandbox arbitrary agents.
