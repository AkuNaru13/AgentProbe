import json
import os
import sqlite3
from contextlib import closing
from contextvars import ContextVar
from pathlib import Path

from .models import Trace, redact_secrets

DATA = Path(__file__).resolve().parents[2] / "data"
DB = Path(os.getenv("AGENTPROBE_DB", DATA / "agentprobe.db"))
owner: ContextVar[str | None] = ContextVar("owner", default=None)


def get_connection(*, shared=False):
    DB.parent.mkdir(exist_ok=True, parents=True)
    uid = owner.get()
    con = sqlite3.connect(
        DB if shared or not uid else DB.with_name(f"{DB.stem}-{uid}.db")
    )
    con.executescript("""
 PRAGMA foreign_keys=ON;
 CREATE TABLE IF NOT EXISTS scenarios(id TEXT PRIMARY KEY,name_key TEXT UNIQUE NOT NULL,payload JSON NOT NULL);
 CREATE TABLE IF NOT EXISTS traces(id TEXT PRIMARY KEY,payload JSON NOT NULL);
 CREATE TABLE IF NOT EXISTS steps(trace_id TEXT REFERENCES traces(id) ON DELETE CASCADE,position INTEGER,payload JSON NOT NULL,PRIMARY KEY(trace_id,position));
 CREATE TABLE IF NOT EXISTS trace_results(id INTEGER PRIMARY KEY,trace_id TEXT REFERENCES traces(id) ON DELETE CASCADE,payload JSON NOT NULL);
 """)
    return con


def save_trace(trace: Trace) -> Trace:
    clean = Trace.model_validate(redact_secrets(trace.model_dump()))
    data = clean.model_dump()
    steps = data.pop("steps")
    with closing(get_connection()) as c, c:
        c.execute("INSERT INTO traces VALUES(?,?)", (clean.id, json.dumps(data)))
        c.executemany(
            "INSERT INTO steps VALUES(?,?,?)",
            ((clean.id, i, json.dumps(s)) for i, s in enumerate(steps)),
        )
    return clean


def read(c, row):
    data = json.loads(row[0])
    data["steps"] = [
        json.loads(x[0])
        for x in c.execute(
            "SELECT payload FROM steps WHERE trace_id=? ORDER BY position",
            (data["id"],),
        )
    ]
    return Trace(**data)


def get_trace(trace_id: str) -> Trace | None:
    with closing(get_connection()) as c:
        row = c.execute("SELECT payload FROM traces WHERE id=?", (trace_id,)).fetchone()
        return read(c, row) if row else None


def list_traces(limit=-1, offset=0) -> list[Trace]:
    with closing(get_connection()) as c:
        return [
            read(c, r)
            for r in c.execute(
                "SELECT payload FROM traces ORDER BY rowid DESC LIMIT ? OFFSET ?",
                (limit, offset),
            )
        ]


def save_result(trace_id: str, result: dict):
    with closing(get_connection()) as c, c:
        c.execute(
            "INSERT INTO trace_results(trace_id,payload) VALUES(?,?)",
            (trace_id, json.dumps(redact_secrets(result))),
        )


def latest(trace_id):
    with closing(get_connection()) as c:
        row = c.execute(
            "SELECT payload FROM trace_results WHERE trace_id=? ORDER BY id DESC LIMIT 1",
            (trace_id,),
        ).fetchone()
        return json.loads(row[0]) if row else None
