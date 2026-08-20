-- Data Quality & Integrity Checks

-- 1. Identify missing values across tables
-- Nulls are expected in days_since_prior_order only for order_number = 1
SELECT 
    COUNT(*) as total_orders,
    SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END) as null_order_id,
    SUM(CASE WHEN user_id IS NULL THEN 1 ELSE 0 END) as null_user_id,
    SUM(CASE WHEN order_dow IS NULL THEN 1 ELSE 0 END) as null_dow,
    SUM(CASE WHEN order_hour_of_day IS NULL THEN 1 ELSE 0 END) as null_hour,
    SUM(CASE WHEN days_since_prior_order IS NULL THEN 1 ELSE 0 END) as null_days_since
FROM orders;

-- Check if any non-first orders have null days_since_prior_order
SELECT COUNT(*) as invalid_null_days_since
FROM orders
WHERE order_number > 1 AND days_since_prior_order IS NULL;

-- 2. Check for duplicates in primary keys
-- Check duplicate orders
SELECT order_id, COUNT(*) 
FROM orders 
GROUP BY order_id 
HAVING COUNT(*) > 1;

-- Check duplicate order items
SELECT order_id, product_id, COUNT(*) 
FROM order_products 
GROUP BY order_id, product_id 
HAVING COUNT(*) > 1;

-- 3. Verify value constraints and logical boundaries
-- Check if DOW or hour is out of range
SELECT COUNT(*) as out_of_bounds_time
FROM orders
WHERE order_dow NOT BETWEEN 0 AND 6
   OR order_hour_of_day NOT BETWEEN 0 AND 23;

-- Check check constraint for reordered column
SELECT COUNT(*) as invalid_reorder_values
FROM order_products
WHERE reordered NOT IN (0, 1);

-- 4. Check referential integrity
-- Find order items with no parent order
SELECT COUNT(*) as orphaned_items
FROM order_products op
LEFT JOIN orders o ON op.order_id = o.order_id
WHERE o.order_id IS NULL;

-- Find order items with no parent product
SELECT COUNT(*) as orphaned_products
FROM order_products op
LEFT JOIN products p ON op.product_id = p.product_id
WHERE p.product_id IS NULL;
