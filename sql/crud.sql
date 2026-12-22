
-- =====================================================================
-- PART 3B — CRUD operations (SQLite)
-- =====================================================================

-- C1. INSERT a new product
INSERT INTO products (
    product_id,
    product_name,
    category,
    unit_price
)
VALUES (
    'P26',
    'Steel Water Bottle',
    'Sports',
    349.0
);


-- C2. UPDATE: increase Wireless Mouse price by 10%
UPDATE products
SET unit_price = ROUND(unit_price * 1.10, 2)
WHERE product_name = 'Wireless Mouse';


-- C3. INSERT a new customer
INSERT INTO customers (
    customer_id,
    customer_name,
    email,
    city,
    segment,
    signup_date
)
VALUES (
    'C201',
    'Test Candidate',
    'test.candidate@example.com',
    'Pune',
    'Consumer',
    '2025-12-01'
);


-- C4. DELETE all cancelled orders
DELETE FROM orders
WHERE status = 'Cancelled';
