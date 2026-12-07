"""Offset-pagination client with mock client-credentials token refresh and rate-limit pause."""
import time
import requests


def fetch_all(url, client_id="demo-client", client_secret="demo-secret", session=None):
    http = session or requests.Session()
    token = None
    results = []
    offset = 0
    limit = 100

    def refresh_token():
        response = http.post(
            url.rstrip("/") + "/mock-token",
            data={"grant_type": "client_credentials", "client_id": client_id,
                  "client_secret": client_secret},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()["access_token"]

    while True:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        response = http.get(
            url, params={"offset": offset, "limit": limit},
            headers=headers, timeout=10,
        )
        if response.status_code == 401:
            token = refresh_token()
            headers = {"Authorization": f"Bearer {token}"}
            response = http.get(
                url, params={"offset": offset, "limit": limit},
                headers=headers, timeout=10,
            )
        response.raise_for_status()
        batch = response.json()
        if isinstance(batch, dict):
            batch = batch.get("items", [])
        results.extend(batch)
        remaining = response.headers.get("X-RateLimit-Remaining")
        if remaining == "0":
            time.sleep(float(response.headers.get("X-RateLimit-Reset", "1")))
        if len(batch) < limit:
            break
        offset += limit
    return results
