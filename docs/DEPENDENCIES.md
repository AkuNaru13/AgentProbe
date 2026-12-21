# Candidate review · no packages adopted
Expected upstream license families are screening notes. Verify exact releases, bundled assets and transitives before installation. Links identify sources to check.

|Layer|Candidate and expected terms|Decision and risk|
|---|---|---|
|Core|Python 3.13 stdlib argparse, json, sqlite3 (PSF, SQLite public domain)|Avoid CLI and ORM dependencies. Parameterize SQL and own migrations. Defer SQLAlchemy (MIT) until query complexity warrants it.|
|Validation|[Pydantic](https://github.com/pydantic/pydantic) v2 MIT|Strict models and schema export. Verify Windows pydantic-core wheels and rejection of coerced types.|
|Viewer API|[FastAPI](https://github.com/fastapi/fastapi) MIT, [Uvicorn](https://github.com/encode/uvicorn) BSD-3-Clause|Optional extra for typed contracts and same-origin static hosting. Check Starlette compatibility.|
|Client|[React](https://github.com/facebook/react) MIT, [TypeScript](https://github.com/microsoft/TypeScript) Apache-2.0, [Vite](https://github.com/vitejs/vite) MIT|Build local static assets. Check Node 26 engine range and native bundler support. Start with CSS variables. Tailwind MIT optional if repeated utilities justify build complexity.|
|QA|[pytest](https://github.com/pytest-dev/pytest) MIT, [Playwright](https://github.com/microsoft/playwright) Apache-2.0, Ruff MIT, mypy MIT|Dev only. Review browser binary terms and download size separately.|
|Interop|OpenTelemetry and OpenInference conventions|Map IDs, spans and attributes after core stability. Avoid mandatory collectors. Docker Compose optional later given missing Docker and separate desktop terms.|

Before adoption record release date, active maintenance and issue response, SPDX/license files, supported runtimes, known advisories and install scripts. Reject incompatible, abandoned or unresolved high-risk candidates. Lock hashes and npm integrity, audit a public dependency inventory with pip-audit and npm audit after reviewing disclosure, build and test in clean Windows environments. No release, audit or compatibility result is implied.
