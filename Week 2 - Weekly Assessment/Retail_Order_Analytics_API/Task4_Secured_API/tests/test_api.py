import hashlib
import hmac
import json
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from Task4_Secured_API.app.main import app
from Task4_Secured_API.app.database import Base, get_db

TEST_KEY = "test-api-key"
TEST_SECRET = "test-webhook-secret"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("API_KEY", TEST_KEY)
    monkeypatch.setenv("WEBHOOK_SECRET", TEST_SECRET)
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def auth():
    return {"X-API-Key": TEST_KEY}


def test_create_customer_success(client):
    r = client.post("/customers", headers=auth(),
                    json={"name": "Arun", "email": "arun@example.com", "city": "Chennai"})
    assert r.status_code == 201
    assert r.json()["name"] == "Arun"


def test_missing_api_key_returns_401(client):
    r = client.get("/customers")
    assert r.status_code == 401


def test_wrong_api_key_returns_403(client):
    r = client.get("/customers", headers={"X-API-Key": "wrong"})
    assert r.status_code == 403


def test_get_customer_404(client):
    r = client.get("/customers/999", headers=auth())
    assert r.status_code == 404


def test_duplicate_email_returns_409(client):
    payload = {"name": "Arun", "email": "same@example.com", "city": "Chennai"}
    assert client.post("/customers", headers=auth(), json=payload).status_code == 201
    payload["name"] = "Another"
    assert client.post("/customers", headers=auth(), json=payload).status_code == 409


def test_invalid_payload_returns_422(client):
    r = client.post("/customers", headers=auth(),
                    json={"name": "", "email": "not-an-email", "city": "Chennai"})
    assert r.status_code == 422


def test_pagination_and_update_delete(client):
    for n in range(6):
        client.post("/customers", headers=auth(),
                    json={"name": f"Person{n}", "email": f"p{n}@example.com", "city": "Chennai"})
    page = client.get("/customers?page=1&per_page=5", headers=auth())
    assert page.status_code == 200
    assert len(page.json()) == 5
    first_id = page.json()[0]["id"]
    updated = client.put(f"/customers/{first_id}", headers=auth(),
                         json={"name": "Updated", "email": "updated@example.com", "city": "Delhi"})
    assert updated.status_code == 200
    assert client.delete(f"/customers/{first_id}", headers=auth()).status_code == 204


def test_webhook_valid_signature(client):
    body = json.dumps({"event": "order.created", "order_id": 123}).encode()
    signature = hmac.new(TEST_SECRET.encode(), body, hashlib.sha256).hexdigest()
    r = client.post("/webhooks/order-events", content=body,
                    headers={"Content-Type": "application/json", "X-Signature": signature})
    assert r.status_code == 200
    assert r.json() == {"status": "accepted"}


def test_webhook_tampered_signature_returns_401(client):
    body = b'{"event":"order.created","order_id":123}'
    signature = hmac.new(TEST_SECRET.encode(), body, hashlib.sha256).hexdigest()
    r = client.post("/webhooks/order-events", content=body + b" ",
                    headers={"Content-Type": "application/json", "X-Signature": signature})
    assert r.status_code == 401
