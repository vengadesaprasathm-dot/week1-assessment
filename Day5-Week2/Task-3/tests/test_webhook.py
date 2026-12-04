import hashlib
import hmac

from fastapi.testclient import TestClient

import app.main as main_module
from app.main import app

client = TestClient(app)
TEST_SECRET = "test-webhook-secret"


def make_signature(payload: bytes) -> str:
    digest = hmac.new(
        TEST_SECRET.encode("utf-8"), payload, hashlib.sha256
    ).hexdigest()
    return f"sha256={digest}"


def test_valid_signature_returns_200_and_accepted(monkeypatch):
    monkeypatch.setattr(main_module, "WEBHOOK_SECRET", TEST_SECRET)
    payload = b'{"event":"customer.created","customer_id":1}'

    response = client.post(
        "/webhooks/customer-events",
        content=payload,
        headers={"X-Signature": make_signature(payload)},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "accepted"}


def test_tampered_payload_returns_401(monkeypatch):
    monkeypatch.setattr(main_module, "WEBHOOK_SECRET", TEST_SECRET)
    original_payload = b'{"event":"customer.created","customer_id":1}'
    tampered_payload = b'{"event":"customer.created","customer_id":2}'

    response = client.post(
        "/webhooks/customer-events",
        content=tampered_payload,
        headers={"X-Signature": make_signature(original_payload)},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid signature"}


def test_missing_signature_returns_401(monkeypatch):
    monkeypatch.setattr(main_module, "WEBHOOK_SECRET", TEST_SECRET)

    response = client.post(
        "/webhooks/customer-events",
        content=b'{"event":"customer.created"}',
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Missing signature"}


def test_invalid_signature_returns_401(monkeypatch):
    monkeypatch.setattr(main_module, "WEBHOOK_SECRET", TEST_SECRET)

    response = client.post(
        "/webhooks/customer-events",
        content=b'{"event":"customer.created"}',
        headers={"X-Signature": "sha256=not-a-valid-signature"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid signature"}
