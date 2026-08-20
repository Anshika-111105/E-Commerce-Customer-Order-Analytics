-- Answers to the 12 Key Business Intelligence Questions

-- 1. Which products generate the highest order volume?
-- Query: Top products ordered overall
SELECT p.product_name, COUNT(*) as order_count
FROM order_products op
JOIN products p ON op.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY order_count DESC
LIMIT 10;


-- 2. Which departments have the strongest demand?
-- Query: Departments by total items ordered and unique orders
SELECT d.department, COUNT(*) as items_ordered, COUNT(DISTINCT op.order_id) as unique_orders
FROM order_products op
JOIN products p ON op.product_id = p.product_id
JOIN departments d ON p.department_id = d.department_id
GROUP BY d.department
ORDER BY items_ordered DESC;


-- 3. What are the peak ordering hours?
-- Query: Distribution of orders by hour of day
SELECT order_hour_of_day, COUNT(*) as order_count,
       COUNT(*) / (SELECT COUNT(*) FROM orders) * 100 as pct_of_day_orders
FROM orders
GROUP BY order_hour_of_day
ORDER BY order_count DESC;


-- 4. What days have the highest order activity?
-- Query: Distribution of orders by day of week (typically 0=Sunday, 1=Monday)
SELECT order_dow, COUNT(*) as order_count,
       COUNT(*) / (SELECT COUNT(*) FROM orders) * 100 as pct_of_week_orders
FROM orders
GROUP BY order_dow
ORDER BY order_count DESC;


-- 5. Which products have strong reorder behavior?
-- Query: Top products by reorder rate (minimum 10 orders)
SELECT p.product_name, COUNT(*) as order_count, SUM(op.reordered) as reorder_count,
       SUM(op.reordered) / COUNT(*) as reorder_rate
FROM order_products op
JOIN products p ON op.product_id = p.product_id
GROUP BY p.product_id, p.product_name
HAVING order_count >= 10
ORDER BY reorder_rate DESC, order_count DESC
LIMIT 10;


-- 6. How frequently do customers place orders?
-- Query: Average and median days between orders
SELECT 
    AVG(days_since_prior_order) as avg_days_between_orders,
    -- Simple mock median syntax compatible across standard SQL dialects
    (SELECT days_since_prior_order FROM orders WHERE days_since_prior_order IS NOT NULL ORDER BY days_since_prior_order LIMIT 1 OFFSET (SELECT COUNT(*)/2 FROM orders WHERE days_since_prior_order IS NOT NULL)) as median_days_between_orders
FROM orders;


-- 7. What percentage of customers are repeat purchasers?
-- Query: Ratio of customers with more than 1 order to total customers
WITH customer_orders AS (
    SELECT user_id, COUNT(*) as order_count
    FROM orders
    GROUP BY user_id
)
SELECT 
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) / COUNT(*) * 100 as repeat_purchaser_pct
FROM customer_orders;


-- 8. Which departments have the strongest repeat-purchase behavior?
-- Query: Reorder rates by department
SELECT d.department, COUNT(*) as total_items, SUM(op.reordered) as total_reorders,
       SUM(op.reordered) / COUNT(*) as department_reorder_rate
FROM order_products op
JOIN products p ON op.product_id = p.product_id
JOIN departments d ON p.department_id = d.department_id
GROUP BY d.department
ORDER BY department_reorder_rate DESC;


-- 9. What customer segments can be identified?
-- Query: Customers segmented by order volume tier and basket size average
WITH customer_orders AS (
    SELECT 
        o.user_id, 
        COUNT(DISTINCT o.order_id) as total_orders,
        AVG(basket_sizes.basket_size) as avg_basket_size
    FROM orders o
    JOIN (
        SELECT order_id, COUNT(*) as basket_size 
        FROM order_products 
        GROUP BY order_id
    ) basket_sizes ON o.order_id = basket_sizes.order_id
    GROUP BY o.user_id
)
SELECT 
    user_id,
    total_orders,
    avg_basket_size,
    CASE 
        WHEN total_orders >= 10 AND avg_basket_size >= 12 THEN 'High Volume, Large Basket (VIP)'
        WHEN total_orders >= 10 AND avg_basket_size < 12 THEN 'High Volume, Small Basket (Frequent Shopper)'
        WHEN total_orders < 10 AND avg_basket_size >= 12 THEN 'Low Volume, Large Basket (Stock-up Buyer)'
        ELSE 'Low Volume, Small Basket (Occasional Buyer)'
    END as user_segment
FROM customer_orders
ORDER BY total_orders DESC;


-- 10. What products/departments represent potential growth opportunities?
-- Query: Departments with high order volume but low reorder rates (acquisition opportunities)
-- vs departments with low order volume but high reorder rates (niche expansion opportunities)
SELECT 
    d.department, 
    COUNT(*) as total_items,
    SUM(op.reordered) / COUNT(*) as reorder_rate,
    CASE 
        WHEN COUNT(*) > 1000 AND (SUM(op.reordered) / COUNT(*)) < 0.50 THEN 'Acquisition / Traffic Driver (Low Reorder, High Vol)'
        WHEN COUNT(*) < 500 AND (SUM(op.reordered) / COUNT(*)) > 0.60 THEN 'Niche Expansion (High Reorder, Low Vol)'
        ELSE 'Core Segment'
    END as opportunity_type
FROM order_products op
JOIN products p ON op.product_id = p.product_id
JOIN departments d ON p.department_id = d.department_id
GROUP BY d.department
ORDER BY total_items DESC;


-- 11. Are there seasonal or time-based ordering patterns?
-- Query: Order activity by weekend vs weekday and morning vs evening
SELECT 
    CASE WHEN order_dow IN (0, 1) THEN 'Weekend (Sun/Mon)' ELSE 'Weekday' END as day_type,
    CASE 
        WHEN order_hour_of_day BETWEEN 6 AND 11 THEN 'Morning (6-11h)'
        WHEN order_hour_of_day BETWEEN 12 AND 17 THEN 'Afternoon (12-17h)'
        WHEN order_hour_of_day BETWEEN 18 AND 23 THEN 'Evening/Night (18-23h)'
        ELSE 'Overnight (0-5h)'
    END as time_period,
    COUNT(*) as order_count
FROM orders
GROUP BY day_type, time_period
ORDER BY order_count DESC;


-- 12. What operational decisions could be made from the analysis?
-- Analytical summaries for business decision making:
-- A. Staffing/Server capacity based on hourly peaks:
SELECT order_hour_of_day, COUNT(*) as hourly_orders,
       RANK() OVER (ORDER BY COUNT(*) DESC) as order_rank
FROM orders
GROUP BY order_hour_of_day;

-- B. Inventory stocking targets based on product demand velocity:
SELECT p.product_name, COUNT(*) as daily_demand_velocity
FROM order_products op
JOIN products p ON op.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY daily_demand_velocity DESC
LIMIT 10;
