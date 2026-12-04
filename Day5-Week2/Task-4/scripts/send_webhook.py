import hashlib
import hmac
import os

import requests
from dotenv import load_dotenv

load_dotenv()

SECRET = os.getenv("WEBHOOK_SECRET")
URL = "http://127.0.0.1:8002/webhooks/customer-events"


def create_signature(payload):
    digest = hmac.new(
        SECRET.encode("utf-8"),
        payload,
        hashlib.sha256
    ).hexdigest()

    return f"sha256={digest}"


if not SECRET:
    raise RuntimeError("WEBHOOK_SECRET is missing from .env")

payload = b'{"event":"customer.created","customer_id":1}'
signature = create_signature(payload)

print("Sending valid webhook...")
valid_response = requests.post(
    URL,
    data=payload,
    headers={"X-Signature": signature}
)
print("Status:", valid_response.status_code)
print("Response:", valid_response.text)

print("\nSending tampered webhook...")
tampered_payload = b'{"event":"customer.deleted","customer_id":1}'

tampered_response = requests.post(
    URL,
    data=tampered_payload,
    headers={"X-Signature": signature}
)
print("Status:", tampered_response.status_code)
print("Response:", tampered_response.text)