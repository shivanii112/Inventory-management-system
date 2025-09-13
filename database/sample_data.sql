-- Sample Data for Inventory Management System
USE inventory_management;

-- Insert Suppliers
INSERT INTO suppliers (name, contact_person, address, phone, email) VALUES
('TechCorp Solutions', 'John Smith', '123 Technology Blvd, San Francisco, CA 94105', '+1-555-0101', 'orders@techcorp.com'),
('Global Electronics', 'Sarah Johnson', '456 Electronics Ave, Austin, TX 73301', '+1-555-0102', 'supply@globalelec.com'),
('Office Supplies Plus', 'Mike Davis', '789 Business St, New York, NY 10001', '+1-555-0103', 'sales@officesupply.com'),
('Industrial Components', 'Lisa Chen', '321 Manufacturing Dr, Chicago, IL 60601', '+1-555-0104', 'info@indcomp.com'),
('Quality Parts Inc', 'Robert Wilson', '654 Parts Lane, Seattle, WA 98101', '+1-555-0105', 'contact@qualityparts.com');

-- Insert Products
INSERT INTO products (name, description, category, unit_price, supplier_id, sku) VALUES
('Wireless Mouse', 'Ergonomic wireless optical mouse with USB receiver', 'Electronics', 29.99, 1, 'WM-001'),
('Bluetooth Keyboard', 'Compact wireless keyboard with backlight', 'Electronics', 79.99, 1, 'KB-002'),
('USB-C Cable', '6ft USB-C to USB-C charging cable', 'Electronics', 19.99, 2, 'CBL-003'),
('Laptop Stand', 'Adjustable aluminum laptop stand', 'Accessories', 49.99, 1, 'LS-004'),
('Office Chair', 'Ergonomic office chair with lumbar support', 'Furniture', 299.99, 3, 'OC-005'),
('Desk Lamp', 'LED desk lamp with adjustable brightness', 'Lighting', 39.99, 3, 'DL-006'),
('Monitor', '24-inch 1080p LED monitor', 'Electronics', 199.99, 2, 'MON-007'),
('Printer Paper', 'A4 white copy paper, 500 sheets', 'Office Supplies', 8.99, 3, 'PP-008'),
('Stapler', 'Heavy-duty desk stapler', 'Office Supplies', 12.99, 3, 'ST-009'),
('Hard Drive', '1TB External USB 3.0 hard drive', 'Electronics', 89.99, 2, 'HD-010'),
('Webcam', '1080p HD webcam with microphone', 'Electronics', 59.99, 1, 'WC-011'),
('Headphones', 'Noise-canceling over-ear headphones', 'Electronics', 149.99, 2, 'HP-012'),
('Notebook', 'Spiral-bound lined notebook, 200 pages', 'Office Supplies', 3.99, 3, 'NB-013'),
('Pen Set', 'Pack of 10 ballpoint pens', 'Office Supplies', 5.99, 3, 'PS-014'),
('Phone Charger', 'Fast charging USB-C phone charger', 'Electronics', 24.99, 1, 'PC-015'),
('Cable Organizer', 'Desk cable management organizer', 'Accessories', 15.99, 4, 'CO-016'),
('Power Strip', '6-outlet surge protector power strip', 'Electronics', 34.99, 4, 'PWR-017'),
('Mousepad', 'Large gaming mousepad with RGB lighting', 'Accessories', 25.99, 1, 'MP-018'),
('Desk Organizer', 'Bamboo desktop organizer with compartments', 'Accessories', 32.99, 3, 'DO-019'),
('Whiteboard', 'Magnetic dry erase whiteboard 24x36', 'Office Supplies', 45.99, 3, 'WB-020');

-- Insert Inventory
INSERT INTO inventory (product_id, quantity_on_hand, minimum_stock_level, maximum_stock_level, location) VALUES
(1, 45, 10, 100, 'Main Warehouse'),
(2, 12, 5, 50, 'Main Warehouse'),
(3, 78, 20, 200, 'Main Warehouse'),
(4, 23, 5, 40, 'Main Warehouse'),
(5, 8, 3, 25, 'Main Warehouse'),
(6, 34, 8, 60, 'Main Warehouse'),
(7, 15, 5, 30, 'Main Warehouse'),
(8, 156, 50, 500, 'Main Warehouse'),
(9, 28, 10, 80, 'Main Warehouse'),
(10, 19, 8, 40, 'Main Warehouse'),
(11, 7, 5, 35, 'Main Warehouse'),
(12, 22, 10, 50, 'Main Warehouse'),
(13, 89, 25, 200, 'Main Warehouse'),
(14, 67, 30, 150, 'Main Warehouse'),
(15, 31, 15, 80, 'Main Warehouse'),
(16, 18, 8, 50, 'Main Warehouse'),
(17, 14, 6, 40, 'Main Warehouse'),
(18, 26, 10, 60, 'Main Warehouse'),
(19, 11, 5, 30, 'Main Warehouse'),
(20, 9, 4, 25, 'Main Warehouse');

-- Insert Sample Transactions (Recent activity)
INSERT INTO transactions (product_id, transaction_type, quantity, unit_price, notes, user_id, reference_number) VALUES
-- Stock IN transactions (restocking)
(1, 'IN', 50, 29.99, 'Restock from TechCorp', 'admin', 'PO-2024-001'),
(2, 'IN', 25, 79.99, 'New shipment', 'admin', 'PO-2024-002'),
(3, 'IN', 100, 19.99, 'Bulk order from Global Electronics', 'admin', 'PO-2024-003'),
(8, 'IN', 200, 8.99, 'Monthly paper supply', 'admin', 'PO-2024-004'),

-- Stock OUT transactions (sales/usage)
(1, 'OUT', 5, 29.99, 'Sold to customer ABC Corp', 'sales_user', 'SO-2024-001'),
(2, 'OUT', 13, 79.99, 'Bulk sale to office client', 'sales_user', 'SO-2024-002'),
(3, 'OUT', 22, 19.99, 'Multiple small orders', 'sales_user', 'SO-2024-003'),
(5, 'OUT', 17, 299.99, 'Office furniture order', 'sales_user', 'SO-2024-004'),
(7, 'OUT', 15, 199.99, 'Monitor sale to school', 'sales_user', 'SO-2024-005'),
(8, 'OUT', 44, 8.99, 'Various office orders', 'sales_user', 'SO-2024-006'),
(11, 'OUT', 28, 59.99, 'Webcam sales', 'sales_user', 'SO-2024-007'),
(12, 'OUT', 28, 149.99, 'Headphone sales', 'sales_user', 'SO-2024-008'),

-- Adjustment transactions (corrections, damaged goods, etc.)
(4, 'ADJUSTMENT', -2, 49.99, 'Damaged during shipping', 'warehouse_mgr', 'ADJ-2024-001'),
(6, 'ADJUSTMENT', -1, 39.99, 'Defective unit returned', 'warehouse_mgr', 'ADJ-2024-002'),
(13, 'ADJUSTMENT', 5, 3.99, 'Found extra inventory during count', 'warehouse_mgr', 'ADJ-2024-003'),
(14, 'ADJUSTMENT', -3, 5.99, 'Lost items during move', 'warehouse_mgr', 'ADJ-2024-004');

-- Add some older transactions for trend analysis (past 3 months)
INSERT INTO transactions (product_id, transaction_type, quantity, unit_price, transaction_date, notes, user_id, reference_number) VALUES
(1, 'IN', 75, 29.99, DATE_SUB(NOW(), INTERVAL 90 DAY), 'Q1 Restock', 'admin', 'PO-2024-Q1-001'),
(2, 'IN', 40, 79.99, DATE_SUB(NOW(), INTERVAL 85 DAY), 'Q1 Restock', 'admin', 'PO-2024-Q1-002'),
(3, 'IN', 150, 19.99, DATE_SUB(NOW(), INTERVAL 80 DAY), 'Q1 Restock', 'admin', 'PO-2024-Q1-003'),
(1, 'OUT', 30, 29.99, DATE_SUB(NOW(), INTERVAL 75 DAY), 'Q1 Sales', 'sales_user', 'SO-2024-Q1-001'),
(2, 'OUT', 15, 79.99, DATE_SUB(NOW(), INTERVAL 70 DAY), 'Q1 Sales', 'sales_user', 'SO-2024-Q1-002'),
(3, 'OUT', 50, 19.99, DATE_SUB(NOW(), INTERVAL 65 DAY), 'Q1 Sales', 'sales_user', 'SO-2024-Q1-003'),

(5, 'IN', 20, 299.99, DATE_SUB(NOW(), INTERVAL 60 DAY), 'Q2 Restock', 'admin', 'PO-2024-Q2-001'),
(6, 'IN', 45, 39.99, DATE_SUB(NOW(), INTERVAL 55 DAY), 'Q2 Restock', 'admin', 'PO-2024-Q2-002'),
(7, 'IN', 35, 199.99, DATE_SUB(NOW(), INTERVAL 50 DAY), 'Q2 Restock', 'admin', 'PO-2024-Q2-003'),
(5, 'OUT', 5, 299.99, DATE_SUB(NOW(), INTERVAL 45 DAY), 'Q2 Sales', 'sales_user', 'SO-2024-Q2-001'),
(6, 'OUT', 10, 39.99, DATE_SUB(NOW(), INTERVAL 40 DAY), 'Q2 Sales', 'sales_user', 'SO-2024-Q2-002'),
(7, 'OUT', 5, 199.99, DATE_SUB(NOW(), INTERVAL 35 DAY), 'Q2 Sales', 'sales_user', 'SO-2024-Q2-003'),

(11, 'IN', 40, 59.99, DATE_SUB(NOW(), INTERVAL 30 DAY), 'Q3 Restock', 'admin', 'PO-2024-Q3-001'),
(12, 'IN', 60, 149.99, DATE_SUB(NOW(), INTERVAL 25 DAY), 'Q3 Restock', 'admin', 'PO-2024-Q3-002'),
(11, 'OUT', 5, 59.99, DATE_SUB(NOW(), INTERVAL 20 DAY), 'Q3 Sales', 'sales_user', 'SO-2024-Q3-001'),
(12, 'OUT', 10, 149.99, DATE_SUB(NOW(), INTERVAL 15 DAY), 'Q3 Sales', 'sales_user', 'SO-2024-Q3-002');

-- Display summary information
SELECT 'Database populated successfully!' as Status;
SELECT COUNT(*) as supplier_count FROM suppliers;
SELECT COUNT(*) as product_count FROM products;
SELECT COUNT(*) as inventory_records FROM inventory;
SELECT COUNT(*) as transaction_count FROM transactions;