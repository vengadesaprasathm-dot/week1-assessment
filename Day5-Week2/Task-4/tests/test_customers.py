def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_customer(client, auth_headers):
    response = client.post(
        "/customers",
        headers=auth_headers,
        json={"name": "Arun", "email": "arun@example.com"}
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Arun"


def test_list_customers(client, auth_headers):
    client.post(
        "/customers",
        headers=auth_headers,
        json={"name": "Arun", "email": "arun@example.com"}
    )

    response = client.get(
        "/customers?page=1&page_size=5",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["items"]) == 1


def test_get_customer(client, auth_headers):
    created = client.post(
        "/customers",
        headers=auth_headers,
        json={"name": "Priya", "email": "priya@example.com"}
    ).json()

    response = client.get(
        f"/customers/{created['id']}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["email"] == "priya@example.com"


def test_update_customer(client, auth_headers):
    created = client.post(
        "/customers",
        headers=auth_headers,
        json={"name": "Kumar", "email": "kumar@example.com"}
    ).json()

    response = client.put(
        f"/customers/{created['id']}",
        headers=auth_headers,
        json={"name": "Kumar Updated", "email": "kumar.updated@example.com"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Kumar Updated"


def test_delete_customer(client, auth_headers):
    created = client.post(
        "/customers",
        headers=auth_headers,
        json={"name": "Meena", "email": "meena@example.com"}
    ).json()

    response = client.delete(
        f"/customers/{created['id']}",
        headers=auth_headers
    )

    assert response.status_code == 204


def test_missing_api_key(client):
    response = client.get("/customers")
    assert response.status_code == 401


def test_invalid_api_key(client):
    response = client.get(
        "/customers",
        headers={"X-API-Key": "wrong-key"}
    )
    assert response.status_code == 401


def test_customer_not_found(client, auth_headers):
    response = client.get(
        "/customers/9999",
        headers=auth_headers
    )
    assert response.status_code == 404


def test_duplicate_customer_email(client, auth_headers):
    payload = {"name": "Arun", "email": "duplicate@example.com"}

    first = client.post(
        "/customers",
        headers=auth_headers,
        json=payload
    )
    second = client.post(
        "/customers",
        headers=auth_headers,
        json=payload
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_invalid_customer_payload(client, auth_headers):
    response = client.post(
        "/customers",
        headers=auth_headers,
        json={"name": "", "email": "not-an-email"}
    )

    assert response.status_code == 422


def test_invalid_pagination(client, auth_headers):
    response = client.get(
        "/customers?page=0",
        headers=auth_headers
    )

    assert response.status_code == 422