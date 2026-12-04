import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite://"
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
TEST_API_KEY = "test-day4-key"


@pytest.fixture()
def client(monkeypatch):
    import app.auth as auth_module
    monkeypatch.setattr(auth_module, "API_KEY", TEST_API_KEY)
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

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


def auth_headers():
    return {"X-API-Key": TEST_API_KEY}


def customer_payload(email="arun@example.com", name="Arun Kumar"):
    return {"name": name, "email": email, "phone": "9876543210", "city": "Chennai"}


def test_missing_api_key_returns_401(client):
    response = client.get("/customers")
    assert response.status_code == 401


def test_invalid_api_key_returns_403(client):
    response = client.get("/customers", headers={"X-API-Key": "wrong"})
    assert response.status_code == 403


def test_create_customer_returns_201(client):
    response = client.post("/customers", json=customer_payload(), headers=auth_headers())
    assert response.status_code == 201
    assert response.json()["email"] == "arun@example.com"


def test_duplicate_email_returns_409(client):
    client.post("/customers", json=customer_payload(), headers=auth_headers())
    response = client.post("/customers", json=customer_payload(), headers=auth_headers())
    assert response.status_code == 409


def test_list_customers_pagination(client):
    for index in range(3):
        client.post(
            "/customers",
            json=customer_payload(email=f"user{index}@example.com"),
            headers=auth_headers(),
        )
    response = client.get("/customers?page=1&per_page=2", headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["page"] == 1
    assert response.json()["per_page"] == 2
    assert response.json()["total"] == 3
    assert len(response.json()["items"]) == 2


def test_unknown_customer_returns_404(client):
    response = client.get("/customers/999", headers=auth_headers())
    assert response.status_code == 404


def test_update_customer(client):
    created = client.post("/customers", json=customer_payload(), headers=auth_headers()).json()
    response = client.put(
        f"/customers/{created['id']}",
        json=customer_payload(name="Arun Updated"),
        headers=auth_headers(),
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Arun Updated"


def test_update_duplicate_email_returns_409(client):
    first = client.post("/customers", json=customer_payload(), headers=auth_headers()).json()
    client.post(
        "/customers",
        json=customer_payload(email="priya@example.com", name="Priya"),
        headers=auth_headers(),
    )
    response = client.put(
        f"/customers/{first['id']}",
        json=customer_payload(email="priya@example.com"),
        headers=auth_headers(),
    )
    assert response.status_code == 409


def test_delete_customer_returns_204(client):
    created = client.post("/customers", json=customer_payload(), headers=auth_headers()).json()
    response = client.delete(f"/customers/{created['id']}", headers=auth_headers())
    assert response.status_code == 204
    missing = client.get(f"/customers/{created['id']}", headers=auth_headers())
    assert missing.status_code == 404
