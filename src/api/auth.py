"""API-key gated local accounts. Identity always comes from a verified token."""

import os
import time
from contextlib import closing
from secrets import token_urlsafe
from sqlite3 import IntegrityError
from typing import Annotated
from uuid import uuid4

import bcrypt
import jwt
from fastapi import Depends, HTTPException, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr, SecretStr

from src.tracevouch import storage

SECRET = os.getenv("JWT_SECRET") or token_urlsafe(48)
if len(SECRET.encode()) < 32:
    raise RuntimeError("Set JWT_SECRET to at least 32 random bytes or leave it unset")
bearer = HTTPBearer(auto_error=False)
DUMMY = bcrypt.hashpw(os.urandom(24), bcrypt.gensalt(rounds=12))


class Credentials(BaseModel):
    email: EmailStr
    password: SecretStr


class User(BaseModel):
    id: str
    email: str


def accounts():
    db = storage.get_connection(shared=True)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id TEXT PRIMARY KEY,email TEXT NOT NULL UNIQUE COLLATE NOCASE,
      hashed_password BLOB NOT NULL,is_active INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS sessions(
      id TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id),expires INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS attempts(
      ip TEXT, action TEXT, started INTEGER, hits INTEGER, PRIMARY KEY(ip,action));
    """)
    return db


def throttle(request: Request, response: Response):
    now = int(time.time())
    with closing(accounts()) as db, db:
        hits, start = db.execute(
            """
          INSERT INTO attempts VALUES(?,?,?,1) ON CONFLICT(ip,action) DO UPDATE SET
          hits=CASE WHEN started<=excluded.started-60 THEN 1 ELSE hits+1 END,
          started=CASE WHEN started<=excluded.started-60 THEN excluded.started ELSE started END
          RETURNING hits,started""",
            (request.client.host if request.client else "local", request.scope["path"], now),
        ).fetchone()
    limit = 10 if request.scope["endpoint"] is login else 5
    headers = {
        "X-RateLimit-Limit": str(limit),
        "X-RateLimit-Remaining": str(max(0, limit - hits)),
    }
    if hits > limit:
        raise HTTPException(
            429,
            "Try again later",
            headers={**headers, "Retry-After": str(start + 60 - now)},
        )
    response.headers.update(headers)


def issue(db, uid):
    now = int(time.time())
    sid = uuid4().hex
    db.execute("DELETE FROM sessions WHERE expires<=?", (now,))
    db.execute("INSERT INTO sessions VALUES(?,?,?)", (sid, uid, now + 3600))
    token = jwt.encode(
        {"sub": uid, "iat": now, "exp": now + 3600, "jti": sid},
        SECRET,
        algorithm="HS256",
    )
    return {"access_token": token, "token_type": bearer.model.scheme}


def registration_password(password: SecretStr) -> bytes:
    raw = password.get_secret_value()
    if len(raw) < 8 or len(raw.encode()) > 72 or any(c.isspace() for c in raw):
        raise HTTPException(
            422, "Use at least 8 characters, no whitespace and at most 72 UTF-8 bytes"
        )
    return raw.encode()


def register(data: Credentials):
    hashed = bcrypt.hashpw(registration_password(data.password), bcrypt.gensalt(rounds=12))
    uid = str(uuid4())
    with closing(accounts()) as db, db:
        try:
            db.execute(
                "INSERT INTO users(id,email,hashed_password) VALUES(?,?,?)",
                (uid, data.email.casefold(), hashed),
            )
        except IntegrityError:
            raise HTTPException(409, "Account unavailable") from None
        return issue(db, uid)


def login(data: Credentials):
    raw = data.password.get_secret_value().encode()
    with closing(accounts()) as db, db:
        row = db.execute(
            "SELECT id,hashed_password,is_active FROM users WHERE email=?",
            (data.email.casefold(),),
        ).fetchone()
        if (
            len(raw) > 72
            or not bcrypt.checkpw(raw, row[1] if row else DUMMY)
            or not row
            or not row[2]
        ):
            raise HTTPException(401, "Invalid credentials")
        return issue(db, row[0])


def identity(
    request: Request,
    token: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
):
    if "authorization" not in request.headers:
        return None
    if not token:
        raise HTTPException(401, "Invalid session")
    try:
        claims = jwt.decode(
            token.credentials,
            SECRET,
            algorithms=["HS256"],
            options={"require": ["exp", "iat", "sub", "jti"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid session") from None
    with closing(accounts()) as db:
        row = db.execute(
            """SELECT users.id,email FROM users JOIN sessions ON users.id=user_id
           WHERE users.id=? AND sessions.id=? AND is_active=1 AND expires>?""",
            (claims["sub"], claims["jti"], time.time()),
        ).fetchone()
    if not row:
        raise HTTPException(401, "Invalid session")
    request.state.sid = claims["jti"]
    return User(id=row[0], email=row[1])


async def workspace(user: Annotated[User | None, Depends(identity)]):
    marker = storage.owner.set(user.id if user else None)
    try:
        yield
    finally:
        storage.owner.reset(marker)


def get_current_user(user: Annotated[User | None, Depends(identity)]) -> User:
    if user is None:
        raise HTTPException(401, "Login required")
    return user


def logout(request: Request, user: Annotated[User, Depends(get_current_user)]):
    with closing(accounts()) as db, db:
        db.execute(
            "DELETE FROM sessions WHERE id=? AND user_id=?",
            (request.state.sid, user.id),
        )
