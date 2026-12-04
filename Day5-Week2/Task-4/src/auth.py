import secrets

from fastapi import Header, HTTPException, status
from src.config import API_KEY


def require_api_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key")
):
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key missing"
        )

    if not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )