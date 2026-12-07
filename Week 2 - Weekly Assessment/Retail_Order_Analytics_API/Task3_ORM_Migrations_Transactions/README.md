# Task 3 - ORM, Migrations, Transactions and MongoDB

## Migrations

The model metadata includes `Customer`, `Order` and `Product`. The ORM customer table is named `orm_customers` to keep it separate from Task 1's `customers` analysis table. The first migration intentionally creates Customer without `phone`; the second adds `phone`, so the two-step history is visible.

From the project root:

```powershell
alembic revision --autogenerate -m "create customer order and product tables"
```

For this coursework, compare the generated migration with `alembic/versions/0001_initial.py` supplied in this project. The supplied migration is included so the project is runnable immediately. To demonstrate the required autogenerate workflow on a fresh database, temporarily move the supplied revision files outside `alembic/versions`, generate a revision using the command above, review it, and retain the generated file. Then apply the included/saved migration chain:

```powershell
alembic upgrade head
alembic history
alembic current
```

Do not run a second initial migration on top of the supplied one. The two committed migration files show the intended schema changes and can be applied directly using `alembic upgrade head`.

## Transactions

```powershell
python -m Task3_ORM_Migrations_Transactions.app.transactions
```

The script creates a demo customer if necessary and a separate demo product with stock 10. It places an order for quantity 2, resets demo stock to 10, then deliberately raises an exception after the stock update. The final stock must remain 10.

## MongoDB

Start the MongoDB Windows service, then run:

```powershell
python -m Task3_ORM_Migrations_Transactions.app.mongo_events
```

The five event values total 1300 for customer 1. The script uses stable event IDs so rerunning it does not duplicate those five demo events.
