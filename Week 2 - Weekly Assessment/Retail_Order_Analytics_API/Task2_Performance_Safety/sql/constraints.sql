-- TASK 2: CONSTRAINT VIOLATIONS
DROP TABLE IF EXISTS constraint_orders;
DROP TABLE IF EXISTS constraint_customers;

CREATE TABLE constraint_customers (
    id INTEGER PRIMARY KEY,
    email VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE constraint_orders (
    id INTEGER PRIMARY KEY,
    order_number VARCHAR(30) NOT NULL UNIQUE,
    customer_email VARCHAR(150) NOT NULL,
    amount NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    customer_id INTEGER NOT NULL REFERENCES constraint_customers(id)
);

INSERT INTO constraint_customers VALUES
(1, 'arun@example.com'),
(2, 'priya@example.com');

-- Run each failing statement separately to capture the exact PostgreSQL error.
-- Violation 1: NOT NULL
INSERT INTO constraint_orders VALUES (1, 'ORD-001', NULL, 100, 1);

-- Violation 2: UNIQUE
INSERT INTO constraint_orders VALUES (2, 'ORD-001', 'arun@example.com', 100, 1);
INSERT INTO constraint_orders VALUES (3, 'ORD-001', 'priya@example.com', 200, 2);

-- Violation 3: CHECK
INSERT INTO constraint_orders VALUES (4, 'ORD-004', 'arun@example.com', -10, 1);

-- Violation 4: FOREIGN KEY
INSERT INTO constraint_orders VALUES (5, 'ORD-005', 'arun@example.com', 100, 999);

-- Valid rows after the failed statements have been rolled back by pgAdmin/autocommit.
INSERT INTO constraint_orders VALUES
(10, 'ORD-010', 'arun@example.com', 500, 1),
(11, 'ORD-011', 'priya@example.com', 750, 2);
