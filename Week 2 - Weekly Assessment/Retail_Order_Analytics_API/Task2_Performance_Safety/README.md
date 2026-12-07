# Task 2 - Performance and Safety

1. Run `sql/performance.sql` in pgAdmin. Record the actual Execution Time shown by each EXPLAIN ANALYZE output. The expected times in the assignment are illustrative, not guaranteed.
2. Run `sql/constraints.sql`. In pgAdmin, execute each intentionally invalid INSERT separately (highlight one statement and press F5) so one error does not stop later statements. Record the exact PostgreSQL error text. Then run the two valid INSERT statements.
3. From the project root, run `python Task2_Performance_Safety/src/safe_queries.py`. The normal input should return rows; `1 OR 1=1` should return an empty list. Ensure Task 1 tables exist first.
