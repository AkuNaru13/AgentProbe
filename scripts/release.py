"""Build a local source release from a clean Git revision."""

import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath
from uuid import uuid4


def clean():
    status = subprocess.check_output(
        ["git", "status", "--porcelain=v1", "-z", "--no-renames", "-uall"]
    )
    for entry in status.split(b"\0"):
        if not entry:
            continue
        name = entry[3:].decode(errors="replace")
        if (
            name == ".env"
            or name.startswith("build/")
            or any(
                fnmatchcase(PurePosixPath(name).name, pattern)
                for pattern in ("*.key", "coverage.*", "lighthouse*.json")
            )
        ):
            continue
        raise SystemExit(f"Release blocked by working tree change: {name}")


def compose():
    if not shutil.which("docker"):
        print("Docker not found \u2013 skipping container verification")
        return
    cmd = ["docker", "compose", "-p", "apcheck-" + uuid4().hex]
    try:
        subprocess.run(cmd + ["up", "-d", "--build", "--wait"], check=True)
        for url in ("http://127.0.0.1:8000/health", "http://localhost:5173"):
            subprocess.run(
                [
                    "curl",
                    "-fsS",
                    "--retry",
                    "30",
                    "--retry-connrefused",
                    "--retry-delay",
                    "2",
                    "--max-time",
                    "5",
                    url,
                ],
                stdout=subprocess.DEVNULL,
                check=True,
            )
    finally:
        subprocess.run(cmd + ["down", "-v"], check=True)


def package():
    compose()
    clean()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out = Path("build")
    out.mkdir(exist_ok=True)
    target = out / f"agentprobe-release-{stamp}.tar.gz"
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        archive = Path(tmp) / target.name
        subprocess.run(
            [
                "git",
                "archive",
                "--format=tar.gz",
                "-o",
                str(archive),
                "HEAD",
                "--",
                "src",
                "frontend",
                "tests",
                "data/demos/order_cancel.json",
                "scripts",
                "docs",
                "static",
                ":(top,glob)*.md",
                "LICENSE",
                "LICENSES",
                "Makefile",
                "Dockerfile",
                "docker-compose.yml",
                ".dockerignore",
                ".env.test",
                ".env.example",
                "package.json",
                "requirements.txt",
                "requirements-security.txt",
                "pyproject.toml",
                "pytest.ini",
                "robots.txt",
                "sitemap.xml",
            ],
            check=True,
        )
        with tarfile.open(archive) as bundle:
            for member in bundle:
                path = PurePosixPath(member.name)
                if (
                    not (member.isfile() or member.isdir())
                    or set(path.parts)
                    & {".venv", "node_modules", "dist", "build", "__pycache__"}
                    or path.name.startswith(".env")
                    and member.name not in (".env.test", ".env.example")
                    or path.name.lower().endswith(
                        (".key", ".pem", ".db", ".sqlite", ".sqlite3", ".pyc")
                    )
                ):
                    raise SystemExit(f"Unexpected archive entry: {member.name}")
            for name in (
                "DEPLOY.md",
                "CHECKLIST.md",
                "LICENSE",
                "LICENSES/OFL-1.1.txt",
                "THIRD_PARTY_NOTICES.md",
                "frontend/package-lock.json",
            ):
                bundle.getmember(name)
        if archive.stat().st_size >= 50_000_000:
            raise SystemExit("Archive exceeds local distribution budget")
        archive.rename(target)
    print(f"Created {target} ({target.stat().st_size} bytes)")
    print("Launch with make up (Docker) or follow DEPLOY.md for native startup.")


if __name__ == "__main__":
    clean()
    if sys.argv[1] == "package":
        package()
