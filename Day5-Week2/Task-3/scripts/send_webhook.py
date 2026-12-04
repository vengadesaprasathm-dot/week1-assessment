import hashlib
import hmac
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
URL = "http://127.0.0.1:8001/webhooks/customer-events"


def sign_payload(payload: bytes) -> str:
    digest = hmac.new(
        WEBHOOK_SECRET.encode("utf-8"), payload, hashlib.sha256
    ).hexdigest()
    return f"sha256={digest}"


def main() -> None:
    if not WEBHOOK_SECRET:
        raise SystemExit(
            "WEBHOOK_SECRET is missing. Create the project .env file first."
        )

    valid_payload = b'{"event":"customer.created","customer_id":101}'
    original_signature = sign_payload(valid_payload)

    print("Sending valid webhook...")
    valid_response = requests.post(
        URL,
        data=valid_payload,
        headers={
            "Content-Type": "application/json",
            "X-Signature": original_signature,
        },
        timeout=10,
    )
    print(f"Valid response: {valid_response.status_code} {valid_response.text}")

    tampered_payload = b'{"event":"customer.created","customer_id":999}'
    print("\nSending tampered payload with the original signature...")
    tampered_response = requests.post(
        URL,
        data=tampered_payload,
        headers={
            "Content-Type": "application/json",
            "X-Signature": original_signature,
        },
        timeout=10,
    )
    print(
        f"Tampered response: {tampered_response.status_code} "
        f"{tampered_response.text}"
    )


if __name__ == "__main__":
    main()
