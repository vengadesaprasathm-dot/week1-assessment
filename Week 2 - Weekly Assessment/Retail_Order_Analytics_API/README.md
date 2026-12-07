# Retail Order Analytics and Customer API

This project contains the four connected coursework tasks. It uses PostgreSQL for SQL analysis and the main application database, SQLAlchemy/Alembic for ORM and migrations, MongoDB for order-event analytics, and FastAPI for the secured API.

## 1. Setup (Windows PowerShell)

Open PowerShell in the extracted `Retail_Order_Analytics_API` folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and enter your PostgreSQL password and API/webhook secrets. Do not submit or commit `.env`.

The default PostgreSQL URL uses `localhost:5433` and database `retail_analytics`. Create the database once in pgAdmin or psql:

```sql
CREATE DATABASE retail_analytics;
```

MongoDB is optional for Tasks 1, 2 and 4. For Task 3 MongoDB, start the MongoDB Windows service and use the default local URI in `.env`.

## 2. Run each task

- Task 1: Run `Task1_SQL_Analysis/analysis.sql` in pgAdmin Query Tool. Capture screenshots of the numbered query results.
- Task 2: Run `Task2_Performance_Safety/sql/performance.sql` and `constraints.sql` in pgAdmin. Then run `python Task2_Performance_Safety/src/safe_queries.py`.
- Task 3: From the project root run `alembic upgrade head`, then `python -m Task3_ORM_Migrations_Transactions.app.transactions` and `python -m Task3_ORM_Migrations_Transactions.app.mongo_events`. See the Task 3 README for the migration-generation demonstration.
- Task 4: From the project root run `uvicorn Task4_Secured_API.app.main:app --reload`. Open `http://127.0.0.1:8000/docs`. Run tests with `pytest -q`.

## 3. Important notes

- PostgreSQL and MongoDB services must be running for the respective demonstrations.
- EXPLAIN timings depend on your computer, PostgreSQL version, cache and data distribution. Do not change timings to match the example in the assignment; record the actual output.
- PostgreSQL may choose a sequential scan even after an index is created if the table is small or the filter is not selective. The benchmark script uses 200,000 rows and ANALYZE.
- Task 4 tests use a separate in-memory SQLite test database, so they do not delete or modify your PostgreSQL training data.
- The API uses a development API key and webhook secret from `.env`. Change them for any real deployment.
- The SQL files are repeatable setup/demo scripts where practical. If you rerun a script, it may recreate its task-specific tables.
