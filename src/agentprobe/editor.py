"""Stored scenario fixtures. No recorded action is executed."""

from contextlib import closing
from typing import Literal
from uuid import uuid4

from pydantic import Field, field_validator

from .models import Model, Step, redact_secrets
from .storage import get_connection

Verdict = Literal["pass", "fail", "unknown"]


class ScenarioStep(Step):
    expected_verdict: Verdict

    @field_validator("id", "agent_name")
    @classmethod
    def not_blank(cls, value):
        if not value.strip():
            raise ValueError("Required")
        return value


class Scenario(Model):
    id: str = Field(
        default_factory=lambda: uuid4().hex, pattern=r"^[a-zA-Z0-9_-]{1,100}$"
    )
    name: str = Field(min_length=1, max_length=150)
    description: str = ""
    steps: list[ScenarioStep] = Field(min_length=1, max_length=10000)

    @field_validator("name", mode="before")
    @classmethod
    def normalize(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("steps")
    @classmethod
    def unique(cls, steps):
        if len({s.id for s in steps}) != len(steps):
            raise ValueError("Duplicate step ID")
        return steps


def save(item: Scenario, *, create: bool):
    clean = Scenario.model_validate(redact_secrets(item.model_dump()))
    values = (clean.name.casefold(), clean.model_dump_json(), clean.id)
    with closing(get_connection()) as c, c:
        if create:
            c.execute(
                "INSERT INTO scenarios(name_key,payload,id) VALUES(?,?,?)", values
            )
        elif not c.execute(
            "UPDATE scenarios SET name_key=?,payload=? WHERE id=?", values
        ).rowcount:
            return None
    return clean


def remove(id):
    with closing(get_connection()) as c, c:
        return c.execute("DELETE FROM scenarios WHERE id=?", (id,)).rowcount


def list_all(limit=None, offset=0):
    with closing(get_connection()) as c:
        return [
            Scenario.model_validate_json(row[0])
            for row in c.execute(
                "SELECT payload FROM scenarios ORDER BY rowid DESC LIMIT ? OFFSET ?",
                (-1 if limit is None else limit, offset),
            )
        ]


def observed(step):
    if step.error:
        return "fail"
    value = step.observation
    if isinstance(value, dict):
        value = value.get("verdict")
    if isinstance(value, str) and value.strip().lower() in ("pass", "fail", "unknown"):
        return value.strip().lower()
    return "unknown"


def get(id):
    with closing(get_connection()) as c:
        row = c.execute("SELECT payload FROM scenarios WHERE id=?", (id,)).fetchone()
    return Scenario.model_validate_json(row[0]) if row else None


def run(id):
    item = get(id)
    if not item:
        return None
    results = []
    for step in item.steps:
        actual = observed(step)
        results.append(
            {
                "id": step.id,
                "expected": step.expected_verdict,
                "actual": actual,
                "matched": actual == step.expected_verdict,
            }
        )
    statuses = {r["actual"] for r in results}
    verdict = (
        "unknown" if "unknown" in statuses else "fail" if "fail" in statuses else "pass"
    )
    return {
        "scenario_id": id,
        "verdict": verdict,
        "matched": all(r["matched"] for r in results),
        "results": results,
    }
