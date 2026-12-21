# M5 foundation
Initialized main, created the requested directory tree and installed project-local dependencies. Tailwind v4 and Autoprefixer use npm. Tailwind's Vite plugin handles CSS. ESLint, Prettier and Husky are installed. The generated lint command uses Oxlint. No Git hooks enabled.

Verified pip check, pytest (one passing test), npm lint, TypeScript and Vite build. Both local health endpoints returned the expected JSON. Headless Edge verified connected status, recheck and narrow layout. npm and pip-audit reported no known vulnerabilities at setup. Host loopback was required because sandbox isolation interfered with Windows reload and network access.
