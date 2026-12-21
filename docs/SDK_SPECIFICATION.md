# Python recorder proposal
A caller opens a recorder for one run with agent version, scenario revision, coverage policy and allowed fields. Start a tool span to obtain its ID, finish it with result or sanitized error, link retries explicitly and close the run with output and status. Incomplete spans downgrade coverage. A crash or dropped buffer cannot certify absence. Recorder failures surface to the caller without retrying an action.

Default sink is a local sanitized v1 object. Optional authenticated loopback POST uses a client-generated idempotency key. A retry returns the prior receipt for identical sanitized content and a conflict for changed content. Never send raw inputs by default.

Start with manual instrumentation and JSON import for other languages. Evaluate LangGraph callbacks for tool spans and OpenAI Agents SDK tracing processors for nested spans against conformance fixtures. Disable external exporters for tests. Defer direct HTTP agent invocation because endpoints, credentials and side effects need separate controls.
