# Local HTTP API

Hand-written OpenAPI 3.1 summary. The running service also generates /openapi.json.

```yaml
openapi: 3.1.0
info: {title: AgentProbe, version: 0.2.0}
servers: [{url: 'http://127.0.0.1:8000'}]
paths:
  /health:
    get:
      responses:
        '200': {description: Healthy}
  /traces:
    post:
      requestBody:
        required: true
        content:
          application/json:
            schema: {$ref: '#/components/schemas/Trace'}
      responses:
        '201': {description: Stored trace ID}
        '409': {description: Duplicate ID}
        '413': {description: Payload too large}
        '422': {description: Invalid recording}
    get:
      responses:
        '200': {description: Newest first with latest result or null}
  /traces/{id}:
    parameters: [{$ref: '#/components/parameters/Id'}]
    get:
      responses:
        '200': {description: Trace plus latest result or null}
        '404': {description: Unknown trace}
  /traces/{id}/assert:
    parameters: [{$ref: '#/components/parameters/Id'}]
    post:
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [rules]
              properties:
                rules: {type: array, minItems: 1, maxItems: 32, items: {type: object}}
      responses:
        '200': {description: Stored verdict with results and evidence}
        '404': {description: Unknown trace}
        '422': {description: Invalid rules}
  /traces/{id}/replay:
    parameters: [{$ref: '#/components/parameters/Id'}]
    post:
      responses:
        '200': {description: Ordered recorded steps}
        '404': {description: Unknown trace}
  /scenarios/{id}/run:
    parameters: [{$ref: '#/components/parameters/Id'}]
    post:
      requestBody:
        description: Omit for order-cancel, wrong-owner or missing-owner demos
        content:
          application/json:
            schema: {type: object, required: [id, steps, expected]}
      responses:
        '200': {description: Demo ID and verdict or supplied scenario report}
        '404': {description: Unknown demo}
        '409': {description: Scenario mismatch report}
        '422': {description: Invalid scenario}
components:
  parameters:
    Id: {name: id, in: path, required: true, schema: {type: string}}
  schemas:
    Trace:
      type: object
      required: [id, name, steps, final_response]
      properties:
        id: {type: string, pattern: '^[a-zA-Z0-9_-]{1,100}$'}
        name: {type: string}
        metadata: {type: object}
        final_response: {}
        steps:
          type: array
          minItems: 1
          items:
            type: object
            required: [id, agent_name, action, observation]
            properties:
              id: {type: string}
              agent_name: {type: string}
              action: {}
              observation: {}
              error: {type: [string, 'null']}
```
