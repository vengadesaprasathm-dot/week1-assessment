# Task 4 - Secured API and Integration Tests

## Run API

Create the API table in the configured PostgreSQL database once:

```powershell
python -m Task4_Secured_API.app.init_db
```

Then start the API:

```powershell
uvicorn Task4_Secured_API.app.main:app --reload
```

Swagger: http://127.0.0.1:8000/docs

For protected customer endpoints, click **Authorize** or add header `X-API-Key` using the `API_KEY` value from `.env`. The webhook uses `X-Signature` containing the lowercase HMAC-SHA256 hex digest of the exact raw request body (optionally prefixed with `sha256=`).

## Tests

From the project root:

```powershell
pytest -q Task4_Secured_API/tests
```

The tests create an isolated in-memory SQLite database and override the app's database dependency. They do not require PostgreSQL or change your real database. There are 9 tests, covering create, missing key (401), wrong key (403), not found (404), duplicate email (409), invalid payload (422), pagination/update/delete, valid webhook, and tampered webhook (401).

## Pagination client

`app/client.py` demonstrates offset pagination, refreshes a client-credentials token by posting to `/mock-token` after a 401, and pauses when `X-RateLimit-Remaining` is `0`. The mock token endpoint is expected to be supplied by the API provider or a mock server; this customer API does not expose a production OAuth token endpoint.
