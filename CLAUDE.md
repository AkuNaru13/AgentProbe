# AgentProbe
Follow AGENTS.md for project boundaries. Use the project virtual environment and frontend npm lockfile. See README.md for startup and verification. Keep traces, secrets and runtime data out of commits.

## Known risks

Development keys are public. Use a private API_TOKEN for real data and keep the API on loopback. Redaction is key-based and cannot detect all free-text secrets. SQLite and baselines persist unencrypted. Never reset a populated Compose project without explicit approval. Replay checks recorded evidence only.
