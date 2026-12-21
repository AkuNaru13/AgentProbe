# Local security review · v0.1.0

Local pip-audit and npm audit reported no known vulnerabilities in the installed dependency sets on 21 December 2026. Recheck with python -m pip_audit and npm --prefix frontend audit. Advisory coverage changes. CI audit jobs are advisory and have not run remotely. The requirements snapshot has no hashes. A complete transitive license and provenance review remains outstanding.

The API defaults to Uvicorn loopback. Host and browser origin checks restrict traffic. POST requests are capped at 1 MiB before parsing. Use only on a trusted single-user machine. Trace and scenario requests require X-API-KEY. Set a private API_TOKEN because the development fallback is public. Do not expose through a public proxy. The automated loopback test checks Uvicorn defaults, not every possible launch override.

Case-insensitive key fragments api_key, password, secret, token and authorization trigger recursive masking. Free text, IDs, rule literals and unrelated keys can still contain private data. Use sanitized inputs and inspect downloads before sharing. The SQLite file and baseline JSON are unencrypted and persist until manually removed. No data was purged. History is unpaginated.

Tests cover oversized bodies, secret masking on disk, host and origin rejection, inert shell text and execution limits. React displays text and CSV cells are quoted with formula prefix protection. Replay never executes imported tools. Regex timeouts may yield unknown on expensive inputs. This development release does not sandbox untrusted workloads.
