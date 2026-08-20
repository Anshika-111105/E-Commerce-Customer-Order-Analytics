-- Product and Department Performance Analytics
-- 1. Top 20 Most Ordered Products
SELECT 
    p.product_id,
    p.product_name,
    d.department,
    COUNT(*) as total_orders,
    SUM(op.reordered) as total_reorders,
    SUM(op.reordered) / COUNT(*) as reorder_rate
FROM order_products op
JOIN products p ON op.product_id = p.product_id
JOIN departments d ON p.department_id = d.department_id
GROUP BY p.product_id, p.product_name, d.department
ORDER BY total_orders DESC
LIMIT 20;

-- 2. Top 10 Most Reordered Products (minimum 10 orders to ensure statistical significance)
SELECT 
    p.product_name,
    COUNT(*) as order_count,
    SUM(op.reordered) as reorder_count,
    SUM(op.reordered) / COUNT(*) as product_reorder_rate
FROM order_products op
JOIN products p ON op.product_id = p.product_id
GROUP BY p.product_id, p.product_name
HAVING order_count >= 10
ORDER BY product_reorder_rate DESC, order_count DESC
LIMIT 10;

-- 3. Department Performance Summary
SELECT 
    d.department,
    COUNT(DISTINCT op.order_id) as unique_orders,
    COUNT(*) as total_items_sold,
    SUM(op.reordered) / COUNT(*) as department_reorder_rate,
    COUNT(*) / (SELECT COUNT(*) FROM order_products) * 100 as volume_share_pct
FROM order_products op
JOIN products p ON op.product_id = p.product_id
JOIN departments d ON p.department_id = d.department_id
GROUP BY d.department
ORDER BY total_items_sold DESC;

-- 4. Aisle Performance Summary
SELECT 
    a.aisle,
    d.department,
    COUNT(*) as total_items_sold,
    SUM(op.reordered) / COUNT(*) as aisle_reorder_rate
FROM order_products op
JOIN products p ON op.product_id = p.product_id
JOIN aisles a ON p.aisle_id = a.aisle_id
JOIN departments d ON p.department_id = d.department_id
GROUP BY a.aisle, d.department
ORDER BY total_items_sold DESC
LIMIT 20;
