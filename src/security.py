import secrets
from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from src.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def check_api_key(api_key: str = Depends(api_key_header)):
    if secrets.compare_digest(api_key or "", settings.api_key):
        return api_key

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Access denied: Invalid or missing API key",
    )