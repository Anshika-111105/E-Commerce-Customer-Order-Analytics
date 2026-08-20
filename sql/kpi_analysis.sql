-- Headline KPI Calculations
-- 1. Total Orders & Customers
SELECT 
    COUNT(DISTINCT order_id) as total_orders,
    COUNT(DISTINCT user_id) as total_customers,
    COUNT(DISTINCT order_id) / COUNT(DISTINCT user_id) as avg_orders_per_customer
FROM orders;

-- 2. Average Basket Size (Items per Order)
WITH basket_sizes AS (
    SELECT order_id, COUNT(*) as basket_size
    FROM order_products
    GROUP BY order_id
)
SELECT 
    AVG(basket_size) as avg_basket_size,
    MIN(basket_size) as min_basket_size,
    MAX(basket_size) as max_basket_size
FROM basket_sizes;

-- 3. Overall Reorder Rate
SELECT 
    SUM(reordered) as total_reorders,
    COUNT(*) as total_items,
    SUM(reordered) / COUNT(*) as overall_reorder_rate
FROM order_products;

-- 4. Repeat Purchase Share (Fraction of customers with > 1 order)
WITH customer_order_counts AS (
    SELECT user_id, COUNT(*) as order_count
    FROM orders
    GROUP BY user_id
)
SELECT 
    SUM(CASE WHEN order_count > 1 THEN 1.0 ELSE 0.0 END) / COUNT(*) as repeat_customer_share
FROM customer_order_counts;

-- 5. Peak Order Day & Hour
SELECT 
    (SELECT order_dow FROM orders GROUP BY order_dow ORDER BY COUNT(*) DESC LIMIT 1) as peak_day,
    (SELECT order_hour_of_day FROM orders GROUP BY order_hour_of_day ORDER BY COUNT(*) DESC LIMIT 1) as peak_hour;

-- 6. Top Product, Department, and Aisle by Order Volume
WITH top_product AS (
    SELECT product_id, COUNT(*) as order_count
    FROM order_products
    GROUP BY product_id
    ORDER BY order_count DESC
    LIMIT 1
),
top_dept AS (
    SELECT p.department_id, COUNT(*) as order_count
    FROM order_products op
    JOIN products p ON op.product_id = p.product_id
    GROUP BY p.department_id
    ORDER BY order_count DESC
    LIMIT 1
),
top_aisle AS (
    SELECT p.aisle_id, COUNT(*) as order_count
    FROM order_products op
    JOIN products p ON op.product_id = p.product_id
    GROUP BY p.aisle_id
    ORDER BY order_count DESC
    LIMIT 1
)
SELECT 
    (SELECT product_name FROM products WHERE product_id = (SELECT product_id FROM top_product)) as top_product_name,
    (SELECT department FROM departments WHERE department_id = (SELECT department_id FROM top_dept)) as top_department_name,
    (SELECT aisle FROM aisles WHERE aisle_id = (SELECT aisle_id FROM top_aisle)) as top_aisle_name;
