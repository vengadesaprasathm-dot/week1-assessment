-- TASK 1: SQL ANALYSIS
-- Run this entire file in pgAdmin Query Tool connected to retail_analytics.

-- 1. Create and populate the customers table.
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL
);

INSERT INTO customers (id, name, city) VALUES
(1, 'Arun', 'Chennai'),
(2, 'Priya', 'Mumbai'),
(3, 'Rahul', 'Chennai'),
(4, 'Divya', 'Bangalore');

-- 2. Create orders and insert the three supplied orders plus six additional orders.
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    amount NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    ordered_at DATE NOT NULL
);

INSERT INTO orders (id, customer_id, amount, ordered_at) VALUES
(101, 1, 700, '2026-01-05'),
(102, 1, 600, '2026-02-10'),
(103, 2, 300, '2026-01-20'),
(104, 2, 850, '2026-02-14'),
(105, 3, 1200, '2026-02-18'),
(106, 1, 450, '2026-03-01'),
(107, 3, 500, '2026-03-05'),
(108, 2, 250, '2026-03-09'),
(109, 4, 950, '2026-03-12');

-- 3. Create products and insert JSONB attributes.
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    attrs JSONB NOT NULL
);

INSERT INTO products (id, name, attrs) VALUES
(1, 'Laptop A', '{"brand":"Dell","ram":16}'),
(2, 'Laptop B', '{"brand":"HP","ram":8}');

-- 4. Total sales per customer; show only totals greater than 1000.
SELECT c.id, c.name, SUM(o.amount) AS total_sales
FROM customers c
JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name
HAVING SUM(o.amount) > 1000
ORDER BY total_sales DESC;

-- 5. Customers who have never placed an order.
SELECT c.id, c.name, c.city
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL
ORDER BY c.id;

-- 6. CTE: top customer in each city (ties are resolved by customer id).
WITH customer_totals AS (
    SELECT c.id, c.name, c.city, COALESCE(SUM(o.amount), 0) AS total_sales
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.id
    GROUP BY c.id, c.name, c.city
),
ranked_customers AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY city ORDER BY total_sales DESC, id
    ) AS city_rank
    FROM customer_totals
)
SELECT id, name, city, total_sales
FROM ranked_customers
WHERE city_rank = 1
ORDER BY city;

-- 7. Rank each customer's orders by amount, highest first.
SELECT customer_id, id AS order_id, amount,
       ROW_NUMBER() OVER (
           PARTITION BY customer_id ORDER BY amount DESC, id
       ) AS amount_rank
FROM orders
ORDER BY customer_id, amount_rank;

-- 8. Show the previous order amount for each customer, ordered by date.
SELECT customer_id, id AS order_id, ordered_at, amount,
       LAG(amount) OVER (
           PARTITION BY customer_id ORDER BY ordered_at, id
       ) AS previous_order_amount
FROM orders
ORDER BY customer_id, ordered_at, id;

-- 9. JSONB containment: find Dell products.
SELECT id, name, attrs
FROM products
WHERE attrs @> '{"brand":"Dell"}'::jsonb;

-- 10. Extract RAM value as text using ->>.
SELECT id, name, attrs ->> 'ram' AS ram_gb
FROM products
ORDER BY id;
