"""Gate pip-audit findings using public GitHub advisory severities."""

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen


def severity(finding):
    identifiers = [finding["id"], *finding.get("aliases", [])]
    ids = [i for i in identifiers if re.fullmatch(r"GHSA-[a-z0-9-]+", i)]
    paths = ["/" + i for i in ids] or [
        "?cve_id=" + i for i in identifiers if re.fullmatch(r"CVE-[0-9-]+", i)
    ]
    levels = set()
    for path in paths:
        with urlopen(
            "https://api.github.com/advisories" + path, timeout=15
        ) as response:
            data = json.load(response)
        for item in data if isinstance(data, list) else [data]:
            levels.add(item["severity"].lower())
    return levels or {"unknown"}


def main():
    audit = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", "requirements.txt", "-f", "json"],
        check=False,
        stdout=subprocess.PIPE,
        text=True,
    )

    if audit.returncode not in (0, 1):
        audit.check_returncode()
    count = 0
    blocked = False
    report = json.loads(audit.stdout)
    Path("build").mkdir(exist_ok=True)
    Path("build/pip-audit.json").write_text(audit.stdout, encoding="utf8")
    for package in report["dependencies"]:
        if "skip_reason" in package:
            raise RuntimeError("Audit skipped " + package["name"])
        for finding in package["vulns"]:
            count += 1
            levels = severity(finding)
            fatal = not levels.issubset({"low", "moderate", "medium"})
            blocked |= fatal
            label = "error" if fatal else "warning"
            print(f"::{label}::{package['name']} {finding['id']} {sorted(levels)}")
    return int(blocked or (audit.returncode and not count))


if __name__ == "__main__":
    sys.exit(main())
