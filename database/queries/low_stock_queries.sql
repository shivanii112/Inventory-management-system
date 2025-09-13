-- Low Stock Detection and Business Intelligence Queries
-- These queries support automated monitoring and reporting

-- 1. Basic Low Stock Alert Query
-- Identifies products that need immediate restocking
SELECT 
    p.product_id,
    p.name as product_name,
    p.sku,
    p.category,
    i.quantity_on_hand,
    i.minimum_stock_level,
    i.maximum_stock_level,
    (i.minimum_stock_level - i.quantity_on_hand) as shortage_quantity,
    s.name as supplier_name,
    s.email as supplier_email,
    s.phone as supplier_phone,
    p.unit_price,
    (i.minimum_stock_level - i.quantity_on_hand) * p.unit_price as reorder_cost
FROM products p
JOIN inventory i ON p.product_id = i.product_id
LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
WHERE i.quantity_on_hand <= i.minimum_stock_level
ORDER BY (i.minimum_stock_level - i.quantity_on_hand) DESC;

-- 2. Critical Stock Alert (Zero or negative stock)
SELECT 
    p.product_id,
    p.name as product_name,
    p.sku,
    p.category,
    i.quantity_on_hand,
    s.name as supplier_name,
    s.email as supplier_email,
    'CRITICAL - OUT OF STOCK' as alert_level
FROM products p
JOIN inventory i ON p.product_id = i.product_id
LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
WHERE i.quantity_on_hand <= 0
ORDER BY i.quantity_on_hand ASC;

-- 3. Stock Level Analysis by Category
SELECT 
    p.category,
    COUNT(*) as total_products,
    SUM(CASE WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 1 ELSE 0 END) as low_stock_products,
    SUM(CASE WHEN i.quantity_on_hand <= 0 THEN 1 ELSE 0 END) as out_of_stock_products,
    ROUND(AVG(i.quantity_on_hand), 2) as avg_stock_level,
    SUM(i.quantity_on_hand * p.unit_price) as total_inventory_value
FROM products p
JOIN inventory i ON p.product_id = i.product_id
GROUP BY p.category
ORDER BY low_stock_products DESC;

-- 4. Top Selling Products (based on transactions)
SELECT 
    p.product_id,
    p.name as product_name,
    p.category,
    SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END) as total_sold,
    SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.total_value ELSE 0 END) as total_revenue,
    i.quantity_on_hand as current_stock,
    i.minimum_stock_level,
    CASE 
        WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 'REORDER NEEDED'
        ELSE 'OK'
    END as stock_status
FROM products p
JOIN inventory i ON p.product_id = i.product_id
LEFT JOIN transactions t ON p.product_id = t.product_id 
WHERE t.transaction_date >= DATE_SUB(NOW(), INTERVAL 90 DAY)
GROUP BY p.product_id, p.name, p.category, i.quantity_on_hand, i.minimum_stock_level
HAVING total_sold > 0
ORDER BY total_sold DESC
LIMIT 20;

-- 5. Stock Turnover Analysis
SELECT 
    p.product_id,
    p.name as product_name,
    p.category,
    i.quantity_on_hand as current_stock,
    SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END) as units_sold_90d,
    CASE 
        WHEN i.quantity_on_hand > 0 THEN 
            ROUND((SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END) * 30) / i.quantity_on_hand, 2)
        ELSE 0 
    END as monthly_turnover_rate,
    CASE 
        WHEN SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END) > 0 THEN 
            ROUND(i.quantity_on_hand / (SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END) / 3), 1)
        ELSE 999 
    END as months_of_stock
FROM products p
JOIN inventory i ON p.product_id = i.product_id
LEFT JOIN transactions t ON p.product_id = t.product_id 
WHERE t.transaction_date >= DATE_SUB(NOW(), INTERVAL 90 DAY) OR t.transaction_date IS NULL
GROUP BY p.product_id, p.name, p.category, i.quantity_on_hand
ORDER BY monthly_turnover_rate DESC;

-- 6. Supplier Performance Analysis
SELECT 
    s.supplier_id,
    s.name as supplier_name,
    s.email,
    COUNT(DISTINCT p.product_id) as products_supplied,
    SUM(i.quantity_on_hand) as total_stock_on_hand,
    SUM(i.quantity_on_hand * p.unit_price) as inventory_value,
    SUM(CASE WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 1 ELSE 0 END) as products_needing_reorder,
    ROUND(AVG(CASE 
        WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 0 
        ELSE 1 
    END) * 100, 2) as stock_adequacy_percentage
FROM suppliers s
LEFT JOIN products p ON s.supplier_id = p.supplier_id
LEFT JOIN inventory i ON p.product_id = i.product_id
GROUP BY s.supplier_id, s.name, s.email
HAVING products_supplied > 0
ORDER BY products_needing_reorder DESC, inventory_value DESC;

-- 7. Monthly Transaction Trends
SELECT 
    DATE_FORMAT(t.transaction_date, '%Y-%m') as month,
    t.transaction_type,
    COUNT(*) as transaction_count,
    SUM(t.quantity) as total_quantity,
    SUM(t.total_value) as total_value
FROM transactions t
WHERE t.transaction_date >= DATE_SUB(NOW(), INTERVAL 12 MONTH)
GROUP BY DATE_FORMAT(t.transaction_date, '%Y-%m'), t.transaction_type
ORDER BY month DESC, t.transaction_type;

-- 8. Overstock Analysis (products with too much inventory)
SELECT 
    p.product_id,
    p.name as product_name,
    p.category,
    i.quantity_on_hand,
    i.maximum_stock_level,
    (i.quantity_on_hand - i.maximum_stock_level) as overstock_quantity,
    p.unit_price,
    (i.quantity_on_hand - i.maximum_stock_level) * p.unit_price as overstock_value,
    SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END) as sold_last_90_days
FROM products p
JOIN inventory i ON p.product_id = i.product_id
LEFT JOIN transactions t ON p.product_id = t.product_id 
WHERE i.quantity_on_hand > i.maximum_stock_level
AND (t.transaction_date >= DATE_SUB(NOW(), INTERVAL 90 DAY) OR t.transaction_date IS NULL)
GROUP BY p.product_id, p.name, p.category, i.quantity_on_hand, i.maximum_stock_level, p.unit_price
ORDER BY overstock_value DESC;

-- 9. Zero Movement Products (no transactions in last 90 days)
SELECT 
    p.product_id,
    p.name as product_name,
    p.category,
    i.quantity_on_hand,
    p.unit_price,
    (i.quantity_on_hand * p.unit_price) as tied_up_value,
    MAX(t.transaction_date) as last_transaction_date,
    DATEDIFF(NOW(), MAX(t.transaction_date)) as days_since_last_movement
FROM products p
JOIN inventory i ON p.product_id = i.product_id
LEFT JOIN transactions t ON p.product_id = t.product_id
GROUP BY p.product_id, p.name, p.category, i.quantity_on_hand, p.unit_price
HAVING last_transaction_date IS NULL OR last_transaction_date < DATE_SUB(NOW(), INTERVAL 90 DAY)
ORDER BY tied_up_value DESC;

-- 10. Daily Stock Alert Summary (for automated reporting)
SELECT 
    'LOW_STOCK_ALERT' as alert_type,
    COUNT(*) as product_count,
    SUM(p.unit_price * (i.minimum_stock_level - i.quantity_on_hand)) as estimated_reorder_cost,
    GROUP_CONCAT(DISTINCT p.category) as affected_categories
FROM products p
JOIN inventory i ON p.product_id = i.product_id
WHERE i.quantity_on_hand <= i.minimum_stock_level
UNION ALL
SELECT 
    'OUT_OF_STOCK_ALERT' as alert_type,
    COUNT(*) as product_count,
    SUM(p.unit_price * i.minimum_stock_level) as estimated_reorder_cost,
    GROUP_CONCAT(DISTINCT p.category) as affected_categories
FROM products p
JOIN inventory i ON p.product_id = i.product_id
WHERE i.quantity_on_hand <= 0;