import logging

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Request, status

from app.config import WEBHOOK_SECRET
from app.webhook import verify_signature

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("webhook_receiver")

app = FastAPI(
    title="Day 5 Task 3 - Webhook Receiver",
    description="Receives customer events and verifies HMAC-SHA256 signatures.",
    version="1.0.0",
)


def process_event(raw_body: bytes) -> None:
    """Example background processing: log the accepted event payload."""
    logger.info(
        "Processing customer event in background: %s",
        raw_body.decode("utf-8", errors="replace"),
    )


@app.post("/webhooks/customer-events", status_code=status.HTTP_200_OK)
async def receive_customer_event(
    request: Request,
    background_tasks: BackgroundTasks,
    x_signature: str | None = Header(default=None, alias="X-Signature"),
):
    raw_body = await request.body()

    if not x_signature:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing signature",
        )

    if not verify_signature(raw_body, x_signature, WEBHOOK_SECRET):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature",
        )

    background_tasks.add_task(process_event, raw_body)
    return {"status": "accepted"}
