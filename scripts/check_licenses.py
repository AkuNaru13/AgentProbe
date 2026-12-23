"""Check frontend lockfile and installed Python requirements without network access."""

import json
import re
from importlib import metadata
from pathlib import Path

from packaging.licenses import InvalidLicenseExpression, canonicalize_license_expression
from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
ALIASES = {
    "MIT License": "MIT",
    "ISC License": "ISC",
    "Apache 2.0": "Apache-2.0",
    "Apache License": "Apache-2.0",
    "Apache Software License": "Apache-2.0",
    "PSFL": "PSF-2.0",
}


def python_license(req):
    try:
        dist = metadata.distribution(req.name)
    except metadata.PackageNotFoundError:
        return "missing distribution"
    if dist.version not in req.specifier:
        return f"wrong installed version {dist.version}"
    info = dist.metadata
    if expr := info.get("License-Expression"):
        return expr
    classifiers = [
        c.split(" :: ")[-1]
        for c in info.get_all("Classifier", [])
        if c.startswith("License ::")
    ]
    label = (info.get("License") or ", ".join(classifiers) or "unknown").splitlines()[0]
    # These three distributions use a generic BSD label. Reviewed their full notices.
    if label == "BSD License" and req.name.lower() in {
        "colorama",
        "itsdangerous",
        "jinja2",
    }:
        return "BSD-3-Clause"
    return ALIASES.get(label, label)


def inventory():
    packages = json.loads((ROOT / "frontend/package-lock.json").read_text("utf-8"))[
        "packages"
    ]
    for path, package in packages.items():
        if path:
            yield f"npm {path}", package.get("license")
    for line in (ROOT / "requirements.txt").read_text("utf-8").splitlines():
        pin = line.partition("#")[0].strip()
        if pin:
            req = Requirement(pin)
            if not req.marker or req.marker.evaluate():
                yield f"python {req}", python_license(req)


def approved(expression, allow):
    if not isinstance(expression, str):
        return False
    try:
        expression = canonicalize_license_expression(expression)
    except InvalidLicenseExpression:
        return False
    # Require approval for every alternative and flag exceptions for review.
    terms = set(re.split(r"[()\s]+", expression)) - {"", "AND", "OR"}
    return bool(terms) and terms <= allow


def main():
    allow = set(Path(__file__).with_name("license-allowlist.txt").read_text().split())
    records = list(inventory())
    failures = [(name, expr) for name, expr in records if not approved(expr, allow)]
    npm = sum(name.startswith("npm ") for name, _ in records)
    print(f"Checked {npm} npm and {len(records) - npm} Python dependency records.")
    for name, expr in failures:
        print(f"Unapproved or missing license for {name}: {expr}")
    if failures:
        raise SystemExit(
            "Review package terms and update THIRD_PARTY_NOTICES.md before approval."
        )
    if (ROOT / "LICENSE").read_bytes() != (ROOT / "src/sdk/LICENSE").read_bytes():
        raise SystemExit("SDK LICENSE must match the root LICENSE.")
    print("License checks passed.")


if __name__ == "__main__":
    main()
