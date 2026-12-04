import hashlib
import hmac
import logging

logger = logging.getLogger("webhook")


def build_signature(raw_body: bytes, secret: str) -> str:
    digest = hmac.new(
        secret.encode("utf-8"),
        raw_body,
        hashlib.sha256
    ).hexdigest()

    return f"sha256={digest}"


def verify_signature(
    raw_body: bytes,
    signature: str | None,
    secret: str
) -> bool:
    if not signature or not secret:
        return False

    expected = build_signature(raw_body, secret)

    return hmac.compare_digest(expected, signature.strip())


def process_event(raw_body: bytes):
    logger.info(
        "Accepted customer webhook event: %s",
        raw_body.decode("utf-8", errors="replace")
    )