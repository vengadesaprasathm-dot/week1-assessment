# Day 5 - Task 1: Customer API

FastAPI CRUD API using SQLAlchemy 2, PostgreSQL, Pydantic and Alembic.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:
   ```powershell
   pip install -e ".[dev]"
   ```
3. Copy `.env.example` to `.env` and update `DATABASE_URL` with your PostgreSQL credentials/database.
4. Create the database in PostgreSQL (for example, `customer_db`).
5. Run the migration:
   ```powershell
   alembic upgrade head
   ```
6. Start the API:
   ```powershell
   uvicorn src.main:app --reload
   ```
7. Open `http://127.0.0.1:8000/docs`.

## Endpoints

- `GET /health`
- `POST /customers/`
- `GET /customers/`
- `GET /customers/{customer_id}`
- `PUT /customers/{customer_id}`
- `DELETE /customers/{customer_id}`

## Tests

Run:
```powershell
pytest
```

The tests use an in-memory SQLite database and do not require PostgreSQL.

## Git submission

From the project folder:
```powershell
git init
git add .
git commit -m "Add customer API with SQLAlchemy and Alembic"
git branch -M main
git checkout -b feature/customer-api
```

Create an empty GitHub repository, then:
```powershell
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
git push -u origin feature/customer-api
```

For the submission screenshot, open pgAdmin or psql after running the migration and show the `customers` table structure (or rows) in the `customer_db` database.
