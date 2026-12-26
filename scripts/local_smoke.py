"""Disposable stack for local QA. Run from the checkout root."""

import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack
from email.parser import Parser
from pathlib import Path

import httpx
from dotenv import dotenv_values


def stop(proc):
    # Only stop the disposable server tree started by this run.
    if os.name == "nt":
        if proc.poll() is None:
            subprocess.run(
                ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL, check=False,
            )
    else:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    try:
        proc.wait(6)
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            proc.kill()
        else:
            os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()


def main():
    for port in (8000, 5173):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", port))
    Path("build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir="build") as tmp, ExitStack() as stack:
        env = {
            **os.environ,
            "TRACEVOUCH_DB": str(Path(tmp).resolve() / "tracevouch.db"),
            "API_TOKEN": dotenv_values(".env.test")["API_TOKEN"],
            "PYTHONPATH": "src/sdk",
        }
        for cmd, cwd, url in [
            (
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "src.api.main:app",
                    "--env-file",
                    ".env.test",
                    "--port",
                    "8000",
                    "--host",
                    "127.0.0.1",
                    "--log-level",
                    "warning",
                ],
                ".",
                "http://127.0.0.1:8000/health",
            ),
            (
                [
                    "node",
                    "node_modules/vite/bin/vite.js",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "5173",
                ],
                "frontend",
                "http://127.0.0.1:5173/",
            ),
        ]:
            proc = subprocess.Popen(cmd, cwd=cwd, env=env, start_new_session=os.name != "nt")
            stack.callback(stop, proc)
            for _ in range(100):
                if proc.poll() is not None:
                    raise RuntimeError("Startup failed")
                try:
                    if httpx.get(url, trust_env=False, timeout=1).is_success:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(0.2)
            else:
                raise RuntimeError("Startup timed out")
        subprocess.run(
            [
                "curl.exe" if os.name == "nt" else "curl",
                "-sv",
                "http://127.0.0.1:8000/auth/login",
            ],
            check=True,
        )
        curl = "curl.exe" if os.name == "nt" else "curl"
        head = subprocess.check_output(
            [curl, "-fsSI", "http://127.0.0.1:8000/health"], text=True
        )
        headers = Parser().parsestr(head.partition("\n")[2])
        for name, expected in {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        }.items():
            if headers.get(name) != expected:
                raise RuntimeError(f"Invalid {name}")
        if "object-src 'none'" not in headers.get("Content-Security-Policy", ""):
            raise RuntimeError("Invalid Content-Security-Policy")
        print(head)
        for path in ("robots.txt", "sitemap.xml", ""):
            body = subprocess.check_output(
                [curl, "-fsS", "http://127.0.0.1:5173/" + path]
            )
            if path:
                assert body.replace(b"\r\n", b"\n") == Path(path).read_bytes().replace(
                    b"\r\n", b"\n"
                )
            else:
                for expected in [
                    "Did your agent call the right tool?",
                    "Run TraceVouch locally",
                    "twitter:card",
                    "og:title",
                    "og:image",
                    "og:url",
                    "og:description",
                ]:
                    assert expected.encode() in body
        response = httpx.get("http://127.0.0.1:8000/auth/login", trust_env=False)
        assert (
            response.status_code == 405
            and response.headers["X-Frame-Options"] == "DENY"
        )
        for args in [["-m", "pytest", "tests/", "-q"], ["scripts/check_scenarios.py"]]:
            subprocess.run([sys.executable, *args], env=env, check=True)
        if "--edge" in sys.argv:
            subprocess.run([sys.executable, "scripts/check_ui.py"], env=env, check=True)
            print("Authenticated Edge smoke passed")
        if "--themes" in sys.argv:
            subprocess.run(
                [sys.executable, "scripts/check_themes.py"], env=env, check=True
            )
        import sqlite3
        from contextlib import closing

        files = list(Path(tmp).glob("*.db"))
        assert len(files) >= 2
        for path in files:
            with (
                closing(sqlite3.connect(path)) as db,
                closing(sqlite3.connect(":memory:")) as copy,
            ):
                db.backup(copy)
                assert copy.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        print("SQLite backups verified. Local smoke passed")


def terminate(signum, _frame):
    # Unwind ExitStack on SIGTERM as well as normal exit and Ctrl+C.
    raise SystemExit(128 + signum)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, terminate)
    main()
