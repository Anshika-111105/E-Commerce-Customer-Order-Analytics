-- Customer Behavior and Segmentation Analytics
-- 1. Frequency Distribution of Orders per Customer
SELECT 
    order_count, 
    COUNT(*) as customer_count,
    COUNT(*) / (SELECT COUNT(DISTINCT user_id) FROM orders) * 100 as pct_of_customers
FROM (
    SELECT user_id, COUNT(*) as order_count
    FROM orders
    GROUP BY user_id
) sub
GROUP BY order_count
ORDER BY order_count ASC;

-- 2. Customer Segmentation based on Quantiles (Low/Medium/High Value)
WITH customer_orders AS (
    SELECT user_id, COUNT(*) as total_orders
    FROM orders
    GROUP BY user_id
),
customer_ranks AS (
    SELECT 
        user_id, 
        total_orders,
        PERCENT_RANK() OVER (ORDER BY total_orders) as order_percentile
    FROM customer_orders
)
SELECT 
    user_id,
    total_orders,
    CASE 
        WHEN order_percentile <= 0.33 THEN 'Low Value'
        WHEN order_percentile <= 0.66 THEN 'Medium Value'
        ELSE 'High Value'
    END as customer_segment
FROM customer_ranks
ORDER BY total_orders DESC;

-- 3. High-Value Customer Details (Top 10 Customers by Order Volume)
SELECT 
    user_id, 
    COUNT(*) as total_orders, 
    AVG(order_hour_of_day) as avg_order_hour,
    AVG(days_since_prior_order) as avg_days_between_orders
FROM orders
GROUP BY user_id
ORDER BY total_orders DESC
LIMIT 10;

-- 4. Customer Purchase Timing & Rolling Intervals (Synthetic running time axis)
-- Computes cumulative days and rolling intervals per order
SELECT 
    user_id,
    order_id,
    order_number,
    days_since_prior_order,
    SUM(COALESCE(days_since_prior_order, 0)) OVER (
        PARTITION BY user_id 
        ORDER BY order_number
    ) as cumulative_days
FROM orders
ORDER BY user_id, order_number;
