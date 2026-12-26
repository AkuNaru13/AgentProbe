from .models import Trace
from .storage import DATA


def run(trace_id: str) -> Trace:
    trace = Trace.model_validate_json((DATA / "demos/order_cancel.json").read_bytes())
    trace.id = trace_id
    if trace_id == "wrong-owner":
        trace.steps[0].observation["owned"] = False
    if trace_id == "missing-owner":
        trace.steps.pop(0)
    return Trace.model_validate(trace.model_dump())
