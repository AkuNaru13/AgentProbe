# Local deployment proposal
No installable package yet. Target a project-local Python 3.13 virtual environment on Windows, with locked dependencies and optional viewer extras. Build frontend assets with a verified Node/npm pair and bundle them locally. End users should need neither Node nor Docker for a packaged viewer.

Clean-room acceptance uses a fresh directory, installs from reviewed artifacts, disables outbound access, executes the demo and checks loopback binding, cancellation, persistence and restart. CI uses ephemeral state and fixture mode without starting a server. Do not expose this single-user service through a public interface.
