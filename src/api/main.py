# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AkuNaru13

import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from secrets import token_urlsafe
from sqlite3 import IntegrityError
from typing import Annotated, Any
from uuid import uuid4

from fastapi import APIRouter, Body, Depends, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import ValidationError
from starlette.datastructures import MutableHeaders
from starlette.middleware.trustedhost import TrustedHostMiddleware

from src.agentprobe import __version__, demo_agent, editor, storage
from src.agentprobe.assertions import evaluate, lookup
from src.agentprobe.auth import verify_api_key
from src.agentprobe.editor import Scenario
from src.agentprobe.execution import execute_trace
from src.agentprobe.models import Trace, redact_secrets
from src.agentprobe.replay import replay_trace
from src.agentprobe.scenario import ScenarioMismatchError, run_scenario
from src.api import auth
from src.sdk.agentprobe_sdk.csv_import import parse_csv

app = FastAPI(title="AgentProbe", version=__version__, docs_url=None, redoc_url=None)
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
)


SECURITY_HEADERS = {
    "Cache-Control": "no-cache, no-store",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
        "connect-src 'self'; font-src 'self'; object-src 'none'; "
        "base-uri 'self'; form-action 'self'; frame-ancestors 'none'; report-uri /csp-report;"
    ),
}


@app.exception_handler(Exception)
async def server_error(request, exc):
    # Starlette generates unhandled errors outside application middleware.
    return JSONResponse(
        {"detail": "Internal server error"}, 500, headers=SECURITY_HEADERS
    )


@app.get("/docs", include_in_schema=False)
def swagger(request: Request):
    nonce = token_urlsafe(24)
    request.state.swagger_nonce = nonce
    page = get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="AgentProbe API",
        swagger_favicon_url="data:,",
    )
    return HTMLResponse(
        page.body.decode().replace("<script", f'<script nonce="{nonce}"')
    )


class Guard:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        downstream = send

        async def send(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers.update(SECURITY_HEADERS)
                nonce = scope.get("state", {}).get("swagger_nonce")
                if nonce:
                    policy = SECURITY_HEADERS["Content-Security-Policy"]
                    headers["Content-Security-Policy"] = policy.replace(
                        "script-src 'self'", f"script-src 'self' 'nonce-{nonce}'"
                    ).replace(
                        "style-src 'self'", "style-src 'self' https://cdn.jsdelivr.net"
                    )
            await downstream(message)

        async def forward(request):
            await self.app(scope, request.receive, send)

        response = await guard(Request(scope, receive), forward)
        if response is not None:
            await response(scope, receive, send)


app.add_middleware(Guard)
app.add_middleware(GZipMiddleware, minimum_size=256)


async def guard(request: Request, call_next):
    if request.headers.get("origin") not in (
        None,
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8000",
        "http://localhost:5173",
        "http://localhost:8000",
    ):
        return JSONResponse({"detail": "Origin denied"}, 403)
    if request.method in ("POST", "PUT"):
        report = request.url.path == "/csp-report"
        limit = 16384 if report else 1048576
        body = bytearray()
        async for part in request.stream():
            if len(body) + len(part) > limit:
                return JSONResponse({"detail": "Payload too large"}, 413)
            body.extend(part)
        mime = request.headers.get("content-type", "").split(";")[0]
        if (
            body
            and mime != "application/json"
            and not (report and mime == "application/csp-report")
        ):
            return JSONResponse({"detail": "Expected JSON"}, 415)

        async def receive():
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        request = Request(request.scope, receive)
    return await call_next(request)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"detail": "Invalid request"}, 422)


def report_logger(path: Path):
    logger = logging.getLogger(f"agentprobe.csp.{path.resolve()}")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if logger.handlers:
        return logger
    handler = RotatingFileHandler(
        path, maxBytes=262144, backupCount=3, delay=True, encoding="utf8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    logger.addHandler(handler)
    return logger


report_path = Path("logs/csp.log")
reports = report_logger(report_path)


@app.post("/csp-report", status_code=204, include_in_schema=False)
async def csp_report(request: Request):
    try:
        body = await request.json()
    except (ValueError, RecursionError):
        raise HTTPException(400, "Invalid CSP report") from None
    report = body.get("csp-report") if isinstance(body, dict) else None
    if not isinstance(report, dict):
        raise HTTPException(400, "Invalid CSP report")
    # Never retain request URLs, script samples, policy nonces or client identifiers.
    directive = report.get("effective-directive") or report.get("violated-directive")
    if directive not in (
        "script-src",
        "script-src-elem",
        "script-src-attr",
        "style-src",
        "connect-src",
        "img-src",
        "font-src",
        "frame-ancestors",
        "object-src",
        "base-uri",
        "form-action",
        "default-src",
    ):
        directive = "other"
    blocked = report.get("blocked-uri")
    if blocked not in ("inline", "eval", "data", "blob"):
        blocked = "other"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    reports.info(json.dumps({"directive": directive, "blocked": blocked}))
    return Response(status_code=204)


@app.head("/health", include_in_schema=False)
@app.get("/health")
def health():
    return {"ok": True}


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


protected = APIRouter(dependencies=[Depends(verify_api_key), Depends(auth.workspace)])
for action in (auth.register, auth.login):
    protected.add_api_route(
        "/auth/" + action.__name__,
        action,
        methods=["POST"],
        dependencies=[Depends(auth.throttle)],
    )
protected.add_api_route("/auth/logout", auth.logout, methods=["POST"], status_code=204)


@protected.get("/auth/me")
@protected.get("/dashboard")
def me(user: Annotated[auth.User, Depends(auth.get_current_user)]):
    return user


private = [Depends(auth.get_current_user)]


@protected.get("/traces/my", dependencies=private)
def mine(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    rows = storage.list_traces(limit + 1, offset)
    return {
        "items": [
            dict(t.model_dump(), result=storage.latest(t.id)) for t in rows[:limit]
        ],
        "has_more": len(rows) > limit,
    }


@protected.get("/scenarios/my", dependencies=private)
def my_scenarios(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    rows = editor.list_all(limit + 1, offset)
    return {"items": rows[:limit], "has_more": len(rows) > limit}


@protected.get("/traces/{id}/visualize", dependencies=private)
@protected.post("/traces/{id}/visualize", dependencies=private)
def visualize(id: str):
    steps = load(id)["steps"]
    findings = (storage.latest(id) or {}).get("results", [])
    positions = []

    by_step = {}
    for finding in findings:
        parts = (
            str(finding["evidence"]["path"])
            .replace("[", ".")
            .replace("]", "")
            .split(".")
        )
        if len(parts) >= 2 and parts[0] == "steps":
            target = lookup(steps, parts[1])
            if isinstance(target, dict):
                by_step.setdefault(target["id"], []).append(finding["status"])
    for i, step in enumerate(steps):
        statuses = by_step.get(step["id"], [])
        verdict = (
            "fail"
            if step["error"] or "fail" in statuses
            else "pass"
            if statuses and all(x == "pass" for x in statuses)
            else "unknown"
        )
        positions.append({"id": step["id"], "z": i, "verdict": verdict})
    return {"positions": positions}


def load(id):
    t = storage.get_trace(id)
    if t is None:
        raise HTTPException(404, "Unknown trace")
    return t.model_dump()


def inspect_trace(payload):
    if not isinstance(payload, dict) or payload.get("allow_empty"):
        raise ValueError("Expected a trace object with at least one step")
    trace = Trace.model_validate(redact_secrets(payload))
    execute_trace(trace)
    return trace


@protected.post("/traces/validate")
def validate_trace(payload: Annotated[Any, Body()] = None, csv: bool = False):
    errors = []
    extra = {}
    preview = {}
    try:
        if csv:
            if not isinstance(payload, dict) or not isinstance(
                payload.get("csv_text"), str
            ):
                raise ValueError("Expected csv_text")
            summary, steps, verdicts = parse_csv(payload["csv_text"])
            errors.extend(summary["errors"])
            extra["counts"] = {k: summary[k] for k in ("rows", "valid", "invalid")}
            payload = {
                "id": uuid4().hex,
                "name": "CSV import " + uuid4().hex[:8],
                "steps": steps,
                "final_response": None,
                "metadata": {"expected_verdicts": verdicts},
            }
            if not steps:
                return {"valid": False, "redacted": {}, "errors": errors, **extra}
        trace = inspect_trace(payload)
        preview = trace.model_dump()
        # Validation is not execution history. Do not synthesize capture times.
        preview["metadata"] = redact_secrets(payload.get("metadata", {}))
    except ValidationError as exc:
        errors.extend(validation_errors(exc))
    except RecursionError:
        errors.append("Trace nesting exceeds the supported limit")
    except ValueError as exc:
        errors.append(str(exc))
    return {"valid": not errors, "redacted": preview, "errors": errors, **extra}


@protected.post("/traces", status_code=201)
def upload(trace: dict):
    try:
        t = inspect_trace(trace)
        return {"id": storage.save_trace(t).id}
    except IntegrityError:
        raise HTTPException(409, "Duplicate ID")
    except (ValueError, RecursionError):
        raise HTTPException(422, "Invalid trace or size limit exceeded")


@protected.get("/traces")
def traces():
    return [
        dict(t.model_dump(), result=storage.latest(t.id)) for t in storage.list_traces()
    ]


@protected.get("/traces/by-id/{id}")
@protected.get("/traces/{id}")
def get(id: str):
    return dict(load(id), result=storage.latest(id))


@protected.post("/traces/{id}/assert")
def check(id: str, body: dict | list[dict]):
    trace = load(id)
    rules = body.get("rules") if isinstance(body, dict) else body
    if (
        not isinstance(rules, list)
        or not 1 <= len(rules) <= 32
        or not all(isinstance(r, dict) for r in rules)
    ):
        raise HTTPException(422, "Invalid rules")
    result = evaluate(trace, rules)
    storage.save_result(id, result)
    return result


@protected.post("/traces/{id}/replay")
def replay(id: str):
    return replay_trace(load(id))


@protected.get("/scenarios")
def scenarios(
    limit: Annotated[int | None, Query(ge=1)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Scenario]:
    return editor.list_all(limit, offset)


@protected.get("/scenarios/{id}")
def get_scenario(id: str) -> Scenario:
    item = editor.get(id)
    if item is None:
        raise HTTPException(404, "Unknown scenario")
    return item


def validation_errors(exc: ValidationError):
    return [
        ".".join(map(str, e["loc"])) + ": " + e["msg"]
        for e in exc.errors(include_input=False)
    ]


@protected.post("/scenarios/validate")
def validate_scenario(payload: Annotated[Any, Body()] = None):
    try:
        Scenario.model_validate(payload)
    except ValidationError as exc:
        return {"valid": False, "errors": validation_errors(exc)}
    return {"valid": True, "errors": []}


@protected.post("/scenarios/import")
def import_scenarios(payload: list[Any]):
    created, errors = [], []
    skipped = 0
    for index, record in enumerate(payload, 1):
        try:
            item = Scenario.model_validate(record)
            item.id = uuid4().hex
            created.append(editor.save(item, create=True))
        except ValidationError as exc:
            errors.extend(f"Item {index} · {msg}" for msg in validation_errors(exc))
        except IntegrityError:
            skipped += 1
    return {"created": created, "skipped": skipped, "errors": errors}


@protected.post("/scenarios/run")
def run_scenarios(ids: Annotated[list[str], Body(embed=True, max_length=500)]):
    results = []
    for id in ids:
        report = editor.run(id)
        if report is None:
            raise HTTPException(404, "Unknown scenario")
        results.append({"id": id, "verdict": report["verdict"]})
    return {"results": results}


def persist(item, create):
    try:
        saved = editor.save(item, create=create)
    except IntegrityError:
        raise HTTPException(409, "Scenario name already exists")
    if not saved:
        raise HTTPException(404, "Unknown scenario")
    return saved


@protected.post("/scenarios", status_code=201)
def create_scenario(item: Scenario) -> Scenario:
    item.id = uuid4().hex
    return persist(item, True)


@protected.put("/scenarios/{id}")
def update_scenario(id: str, item: Scenario) -> Scenario:
    if "id" in item.model_fields_set and item.id != id:
        raise HTTPException(422, "Scenario ID mismatch")
    item.id = id
    return persist(item, False)


@protected.delete("/scenarios/{id}", status_code=204)
def delete_scenario(id: str):
    if not editor.remove(id):
        raise HTTPException(404, "Unknown scenario")


@protected.post("/scenarios/{id}/run")
def scenario(id: str, case: dict | None = None):
    if case is None:
        if id not in ("order-cancel", "wrong-owner", "missing-owner"):
            report = editor.run(id)
            if report is not None:
                return report
            raise HTTPException(404, "Unknown scenario")
        t = demo_agent.run(id)
        t.id = id + "-" + uuid4().hex[:8]
        execute_trace(t)
        storage.save_trace(t)
        result = check(
            t.id,
            [
                {"path": "steps.owner.observation.owned", "op": "eq", "value": True},
                {"path": "final_response", "op": "eq", "value": "Cancelled"},
            ],
        )
        return {"id": t.id, "verdict": result["verdict"]}
    try:
        if (
            case["id"] != id
            or len(case["steps"]) > 10
            or len(case["expected"]["rules"]) > 10
        ):
            raise ValueError
        return run_scenario(case)
    except ScenarioMismatchError as e:
        return JSONResponse(e.report, 409)
    except (KeyError, TypeError, ValueError, AttributeError):
        raise HTTPException(422, "Invalid scenario")


app.include_router(protected)
