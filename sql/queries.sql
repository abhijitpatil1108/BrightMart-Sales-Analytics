-- =====================================================================
-- PART 3A — SQL queries (SQLite)
--
-- Replace each   SELECT 'TODO' AS todo;   with your query.
-- * Keep every "-- name: ..." line exactly as it is (the tests look for it).
-- * Return EXACTLY the columns listed, in that order, with those names (use AS).
-- * Write plain SQL — no Python.
--
-- Tables:   customers(customer_id, customer_name, email, city, segment, signup_date)
--           products (product_id, product_name, category, unit_price)
--           orders   (order_id, order_date, customer_id, product_id, quantity, discount, status)
--
-- "Valid sales" = orders with status IN ('Delivered', 'Shipped')
-- revenue        = quantity * unit_price * (1 - discount)     → round money to 2 decimals
-- =====================================================================

-- Q1 (GROUP BY) Number of customers in each segment, largest first.
--    Columns: segment, customer_count
-- name: q1_customers_per_segment

-- name: q1_customers_per_segment
SELECT segment, COUNT(*) AS customer_count
FROM customers
GROUP BY segment
ORDER BY customer_count DESC;

-- name: q2_total_valid_revenue
SELECT ROUND(SUM(o.quantity * p.unit_price * (1 - o.discount)), 2)
       AS total_revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
WHERE o.status IN ('Delivered', 'Shipped');

-- name: q3_top_5_products
SELECT p.product_name,
       p.category,
       ROUND(SUM(o.quantity * p.unit_price * (1 - o.discount)), 2)
       AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
WHERE o.status IN ('Delivered', 'Shipped')
GROUP BY p.product_id, p.product_name, p.category
ORDER BY revenue DESC
LIMIT 5;

-- name: q4_monthly_revenue
SELECT strftime('%Y-%m', o.order_date) AS month,
       ROUND(SUM(o.quantity * p.unit_price * (1 - o.discount)), 2)
       AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
WHERE o.status IN ('Delivered', 'Shipped')
GROUP BY strftime('%Y-%m', o.order_date)
ORDER BY month;

-- name: q5_orders_by_status
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
ORDER BY order_count DESC;

-- name: q6_customers_without_orders
SELECT c.customer_id, c.customer_name
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;

-- name: q7_top_10_customers
SELECT c.customer_id,
       c.customer_name,
       COUNT(DISTINCT o.order_id) AS order_count,
       ROUND(SUM(o.quantity * p.unit_price * (1 - o.discount)), 2)
       AS total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN products p ON o.product_id = p.product_id
WHERE o.status IN ('Delivered', 'Shipped')
GROUP BY c.customer_id, c.customer_name
ORDER BY total_spent DESC
LIMIT 10;

-- name: q8_cities_with_many_orders
SELECT c.city, COUNT(DISTINCT o.order_id) AS order_count
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.status IN ('Delivered', 'Shipped')
GROUP BY c.city
HAVING COUNT(DISTINCT o.order_id) > 150
ORDER BY order_count DESC;

-- name: q9_products_above_avg_price
SELECT product_name, category, unit_price
FROM products
WHERE unit_price > (SELECT AVG(unit_price) FROM products)
ORDER BY unit_price DESC;

-- name: q10_bonus_top3_customers_per_city
WITH customer_spending AS (
    SELECT c.city,
           c.customer_name,
           SUM(o.quantity * p.unit_price * (1 - o.discount))
               AS total_spent
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN products p ON o.product_id = p.product_id
    WHERE o.status IN ('Delivered', 'Shipped')
    GROUP BY c.city, c.customer_id, c.customer_name
),
ranked_customers AS (
    SELECT city,
           customer_name,
           ROUND(total_spent, 2) AS total_spent,
           RANK() OVER (
               PARTITION BY city
               ORDER BY total_spent DESC
           ) AS city_rank
    FROM customer_spending
)
SELECT city, customer_name, total_spent, city_rank
FROM ranked_customers
WHERE city_rank <= 3
ORDER BY city, city_rank;
