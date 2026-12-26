# TraceVouch v0.2.1 — Clearer trace reviews and simpler setup

Failed runs now stand out in the dashboard. The importer shows the 1 MiB limit before you choose a file, and the scenario editor explains how it checks recorded steps without calling tools again.

## What changed

- Follow the sample order cancellation on the homepage and switch between the failed and corrected runs.
- Read shorter sign-in and signup instructions. Page transitions keep outgoing and incoming text separate.
- Install the accessibility checker with the usual frontend dependencies. The extended browser tests no longer need a separate axe-core install.
- Give slower machines up to 30 seconds to reach the login screen during browser tests. Fix lint discovery inside ignored folders and remove the theme script build warning.

## Upgrade from v0.2.0

From the new source directory, install the application requirements and frontend dependencies again. Run these commands with your Python 3.13 environment active.

```sh
python -m pip install -r requirements.txt
npm --prefix frontend ci
```

See the [deployment guide](https://github.com/AkuNaru13/TraceVouch/blob/v0.2.1/DEPLOY.md) for Windows PowerShell instructions and browser checks.

## Python SDK

The SDK version matches the app. Existing v0.2.0 clients need no code changes. Python 3.10+ and HTTPX 0.27+ are still supported.

Download both archives and `SHA256SUMS` into one directory. Check them before installing the wheel.

```sh
sha256sum -c SHA256SUMS
python -m pip install ./tracevouch_sdk-0.2.1-py3-none-any.whl
python -c "from tracevouch_sdk import TraceVouchClient"
```

On Windows, use `Get-FileHash -Algorithm SHA256 .\tracevouch_sdk-0.2.1*` and compare the hashes with `SHA256SUMS`. To install from source, pass `tracevouch_sdk-0.2.1.tar.gz` to pip instead of the wheel.
