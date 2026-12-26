from datetime import UTC, datetime

from .models import Trace, redact_secrets


class InvalidStepError(ValueError):
    pass


class TraceTooLargeError(ValueError):
    pass


def execute_trace(trace: Trace) -> None:
    valid = Trace.model_validate(trace.model_dump())
    times = []
    for i, step in enumerate(valid.steps):
        if i >= 10000 or len(step.model_dump_json()) > 2000:
            raise InvalidStepError("Step limit exceeded")
        times.append(datetime.now(UTC).isoformat())
    valid.metadata["step_timestamps"] = times
    if len(valid.model_dump_json().encode()) > 102400:
        raise TraceTooLargeError("Trace exceeds 100 KiB")
    trace.metadata = redact_secrets(valid.metadata)


def run_scenario(scenario: dict) -> Trace:
    data = scenario
    if "expected" in scenario:
        if len(scenario["steps"]) != 1:
            raise ValueError("Expected one recording")
        data = scenario["steps"][0]["trace"]
    trace = Trace.model_validate(redact_secrets(data))
    execute_trace(trace)
    return trace
