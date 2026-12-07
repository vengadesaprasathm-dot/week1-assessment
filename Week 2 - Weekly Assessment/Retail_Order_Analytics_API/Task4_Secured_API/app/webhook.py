import hashlib
import hmac
import os
from dotenv import load_dotenv
from fastapi import APIRouter, Header, HTTPException, Request

load_dotenv()
router = APIRouter()


@router.post("/webhooks/order-events")
async def receive_order_event(
    request: Request,
    x_signature: str | None = Header(default=None, alias="X-Signature"),
):
    raw_body = await request.body()
    secret = os.getenv("WEBHOOK_SECRET", "change-this-webhook-secret").encode()
    if not x_signature:
        raise HTTPException(status_code=401, detail="Missing signature")
    expected = hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
    supplied = x_signature.removeprefix("sha256=")
    if not hmac.compare_digest(expected, supplied):
        raise HTTPException(status_code=401, detail="Invalid signature")
    # A production receiver should enqueue this payload for background processing.
    return {"status": "accepted"}
