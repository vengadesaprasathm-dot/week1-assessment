-- TASK 2: PERFORMANCE
DROP TABLE IF EXISTS performance_orders;
CREATE TABLE performance_orders (
    id BIGINT PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    amount NUMERIC(10,2) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO performance_orders (id, customer_id, amount)
SELECT n, (n % 1000) + 1, ((n % 500) + 1) * 10
FROM generate_series(1, 200000) AS n;

ANALYZE performance_orders;

-- BEFORE INDEX: keep the EXPLAIN ANALYZE output for your screenshot.
EXPLAIN ANALYZE
SELECT * FROM performance_orders WHERE customer_id = 777;

CREATE INDEX idx_performance_orders_customer_id
ON performance_orders(customer_id);

ANALYZE performance_orders;

-- AFTER INDEX: keep the EXPLAIN ANALYZE output for your screenshot.
EXPLAIN ANALYZE
SELECT * FROM performance_orders WHERE customer_id = 777;

-- Optional: inspect index usage and table size.
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'performance_orders';
