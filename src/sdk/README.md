# Local Python SDK
Run from the project root with the API running. HTTPX is required. Duplicate IDs raise an HTTP status error.

```python
import json
from pathlib import Path
from src.sdk.client import AgentProbeClient

client = AgentProbeClient()
trace = json.loads(Path("data/demos/order_cancel.json").read_text())
key = client.upload_trace(trace)["id"]
print(
    client.run_assertion(
        key, [{"path": "final_response", "op": "eq", "value": "Cancelled"}]
    )
)
print(client.get_trace(key))
print(client.list_traces())
```
