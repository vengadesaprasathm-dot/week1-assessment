import os
import secrets
from fastapi import Header, HTTPException
from dotenv import load_dotenv

load_dotenv()


def require_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")):
    expected = os.getenv("API_KEY", "change-this-development-api-key")
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key missing")
    if not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=403, detail="Invalid API key")
    return x_api_key
