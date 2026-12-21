# Recording contract v0.1.0

[Complete JSON example](../data/demos/order_cancel.json). Strict models reject extra fields. Trace requires a 1–100 character ASCII alphanumeric, underscore or hyphen id, string name, ordered steps and JSON final_response. Optional metadata is an object. Step requires a unique nonempty string id (128 characters maximum), string agent_name, JSON action and JSON observation. Optional error is a string or null. Empty lists require explicit Python allow_empty=True. HTTP ingestion requires steps.

Execution records UTC step_timestamps in metadata. They describe ingestion time. Limits are 2,000 compact JSON characters per step, zero-based indexes below 10,000 and 100 KiB UTF-8 per validated trace including timestamps.

## Rules
Use {"path":"steps.owner.observation.owned","op":"eq","value":true}. Numeric paths select zero-based positions, including steps[0]. For numeric or dotted IDs supply step_id and a relative path. Supported operators are eq, neq, gt, lt, contains, regex and missing. Equality is type strict. Regex searches strings with a 256-character pattern cap and 50 ms timeout. Missing explicitly tests absence. Other operations on absent or directly masked fields yield unknown. Unknown dominates fail, which dominates pass. Empty rules yield unknown in Python.

TraceResult includes verdict, ordered results and evidence. Each finding preserves the rule, status, expected, actual and path/presence evidence. Absent values serialize as null with present false. Use synthetic rule values only.

## Scenario
Put one or more {"trace": recording} objects in steps and supply id and expected containing verdict and rules. Run python -m src.cli check scenario.json. A mismatch raises ScenarioMismatchError carrying the report in Python. The CLI exits 1 for mismatch, 2 for unknown or invalid inputs and 0 for a match. An expected failure can therefore pass a scenario test.
