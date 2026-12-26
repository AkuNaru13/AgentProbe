# TraceVouch Python SDK

Requires Python 3.10+ and a running TraceVouch API. From the repository root, install with `pip install ./src/sdk`. Use `pip install tracevouch-sdk` only after an official index release.

## Quickstart

```python
import os
from uuid import uuid4

from tracevouch_sdk import TraceVouchClient

client = TraceVouchClient(api_key=os.getenv("API_TOKEN", "dev-secret-token"))
trace = {
    "id": uuid4().hex,
    "name": "Order status",
    "steps": [
        {
            "id": "lookup",
            "agent_name": "Orders",
            "action": "Check status",
            "observation": "Cancelled",
        }
    ],
    "final_response": "Cancelled",
}
key = client.upload_trace(trace)["id"]
rules = [{"path": "final_response", "op": "eq", "value": "Cancelled"}]
print(client.run_assertion(key, rules)["verdict"])
```

## Authentication

The client sends `X-API-KEY` to `http://127.0.0.1:8000` by default. Set `API_TOKEN` in both shells before starting the server and running this example. The public fallback `dev-secret-token` is for local development only.

## Stored scenarios

Use `client.list_scenarios()`, `client.create_scenario(name, description, steps)`, `client.update_scenario(id, payload)`, `client.run_scenario(id)` and `client.delete_scenario(id)`. Each step needs an expected_verdict of pass, fail or unknown. Updates replace the full scenario. Run returns the observed verdict and a separate matched flag.
