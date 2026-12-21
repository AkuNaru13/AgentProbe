import os
from secrets import compare_digest
from typing import Annotated

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

API_TOKEN = os.getenv("API_TOKEN", "dev-secret-token")
header = APIKeyHeader(name="X-API-KEY", auto_error=False)


async def verify_api_key(key: Annotated[str | None, Security(header)]) -> None:
    if not key or not compare_digest(key.encode(), API_TOKEN.encode()):
        raise HTTPException(401, "Invalid API key")
