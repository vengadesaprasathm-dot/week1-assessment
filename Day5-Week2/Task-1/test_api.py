import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.database import Base, get_db
from src.main import app

TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=TEST_ENGINE, autoflush=False, autocommit=False)


@pytest.fixture()
def client():
    Base.metadata.create_all(bind=TEST_ENGINE)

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
    Base.metadata.drop_all(bind=TEST_ENGINE)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_customer_crud(client):
    created = client.post("/customers/", json={
        "name": "Arun", "email": "arun@example.com", "phone": "9876543210", "city": "Chennai"
    })
    assert created.status_code == 201
    customer_id = created.json()["id"]

    assert client.get(f"/customers/{customer_id}").status_code == 200
    assert len(client.get("/customers/").json()) == 1

    updated = client.put(f"/customers/{customer_id}", json={"city": "Coimbatore"})
    assert updated.status_code == 200
    assert updated.json()["city"] == "Coimbatore"

    assert client.delete(f"/customers/{customer_id}").status_code == 204
    assert client.get(f"/customers/{customer_id}").status_code == 404
