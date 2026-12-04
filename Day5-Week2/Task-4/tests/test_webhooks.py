from src.webhook import build_signature


def test_valid_webhook(client, monkeypatch):
    import src.main

    monkeypatch.setattr(
        src.main,
        "WEBHOOK_SECRET",
        "test-webhook-secret"
    )

    payload = b'{"event":"customer.created","customer_id":1}'
    signature = build_signature(payload, "test-webhook-secret")

    response = client.post(
        "/webhooks/customer-events",
        content=payload,
        headers={"X-Signature": signature}
    )

    assert response.status_code == 200
    assert response.json() == {"status": "accepted"}


def test_tampered_webhook(client, monkeypatch):
    import src.main

    monkeypatch.setattr(
        src.main,
        "WEBHOOK_SECRET",
        "test-webhook-secret"
    )

    original_payload = b'{"event":"customer.created","customer_id":1}'
    signature = build_signature(
        original_payload,
        "test-webhook-secret"
    )

    tampered_payload = b'{"event":"customer.deleted","customer_id":1}'

    response = client.post(
        "/webhooks/customer-events",
        content=tampered_payload,
        headers={"X-Signature": signature}
    )

    assert response.status_code == 401


def test_missing_webhook_signature(client):
    response = client.post(
        "/webhooks/customer-events",
        json={"event": "customer.created"}
    )

    assert response.status_code == 401