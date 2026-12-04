# Day 5 – Task 2: CRUD Endpoints with API Key

## Features
- `POST /customers` creates a customer (201).
- `GET /customers?page=1&per_page=10` lists customers with pagination (200).
- `GET /customers/{customer_id}` retrieves one customer (404 if unknown).
- `PUT /customers/{customer_id}` updates a customer (404 if unknown, 409 for duplicate email).
- `DELETE /customers/{customer_id}` deletes a customer (204).
- Every customer endpoint requires the `X-API-Key` header.
- Missing API key returns 401; an incorrect API key returns 403.
- Duplicate email addresses return 409.

## Setup (Windows PowerShell)

1. Open PowerShell in this project folder.
2. Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

4. Create your local environment file:

```powershell
Copy-Item .env.example .env
notepad .env
```

Replace `replace-with-your-day4-api-key` with the API key value you used on Day 4. Keep `.env` private and do not include it in your submission ZIP.

5. Start the API:

```powershell
python -m uvicorn app.main:app --reload
```

6. Open Swagger UI: http://127.0.0.1:8000/docs

## Authorize Swagger UI

Click **Authorize** in Swagger UI and enter the API key value. The OpenAPI security scheme sends it as the `X-API-Key` header. You can also provide this header manually:

```text
X-API-Key: your-day4-api-key
```

## Example customer JSON

```json
{
  "name": "Arun Kumar",
  "email": "arun@gmail.com",
  "phone": "9876543210",
  "city": "Chennai"
}
```

## Pagination

Example: `GET /customers?page=1&per_page=10`

- `page` starts at 1.
- `per_page` must be between 1 and 100.
- The response contains `items`, `page`, `per_page`, and `total`.

## Run automated tests

```powershell
python -m pytest -v
```

Tests use a temporary SQLite database and do not require PostgreSQL. The application uses SQLite by default for easy local setup; set `DATABASE_URL` in `.env` if your course setup requires another SQLAlchemy-supported database.
