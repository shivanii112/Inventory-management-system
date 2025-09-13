-- Inventory Management System Database Schema
-- 4 Normalized Tables: suppliers, products, inventory, transactions

-- Create database
CREATE DATABASE IF NOT EXISTS inventory_management;
USE inventory_management;

-- 1. Suppliers Table
CREATE TABLE suppliers (
    supplier_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    contact_person VARCHAR(255),
    address TEXT,
    phone VARCHAR(20),
    email VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 2. Products Table
CREATE TABLE products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100) NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    supplier_id INT,
    sku VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id) ON DELETE SET NULL
);

-- 3. Inventory Table
CREATE TABLE inventory (
    inventory_id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT NOT NULL,
    quantity_on_hand INT NOT NULL DEFAULT 0,
    minimum_stock_level INT NOT NULL DEFAULT 0,
    maximum_stock_level INT NOT NULL DEFAULT 0,
    location VARCHAR(255) DEFAULT 'Main Warehouse',
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    UNIQUE KEY unique_product_location (product_id, location)
);

-- 4. Transactions Table
CREATE TABLE transactions (
    transaction_id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT NOT NULL,
    transaction_type ENUM('IN', 'OUT', 'ADJUSTMENT') NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2),
    total_value DECIMAL(12, 2) GENERATED ALWAYS AS (quantity * unit_price) STORED,
    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    user_id VARCHAR(100) DEFAULT 'system',
    reference_number VARCHAR(100),
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- Create indexes for performance optimization
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_supplier ON products(supplier_id);
CREATE INDEX idx_inventory_product ON inventory(product_id);
CREATE INDEX idx_inventory_stock_level ON inventory(quantity_on_hand, minimum_stock_level);
CREATE INDEX idx_transactions_product ON transactions(product_id);
CREATE INDEX idx_transactions_date ON transactions(transaction_date);
CREATE INDEX idx_transactions_type ON transactions(transaction_type);

-- Create views for common queries
CREATE VIEW low_stock_products AS
SELECT 
    p.product_id,
    p.name,
    p.category,
    p.sku,
    i.quantity_on_hand,
    i.minimum_stock_level,
    i.location,
    s.name as supplier_name,
    s.email as supplier_email
FROM products p
JOIN inventory i ON p.product_id = i.product_id
LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
WHERE i.quantity_on_hand <= i.minimum_stock_level;

CREATE VIEW inventory_value AS
SELECT 
    p.product_id,
    p.name,
    p.category,
    i.quantity_on_hand,
    p.unit_price,
    (i.quantity_on_hand * p.unit_price) as total_value,
    i.location
FROM products p
JOIN inventory i ON p.product_id = i.product_id
WHERE i.quantity_on_hand > 0;

CREATE VIEW recent_transactions AS
SELECT 
    t.transaction_id,
    p.name as product_name,
    p.sku,
    t.transaction_type,
    t.quantity,
    t.unit_price,
    t.total_value,
    t.transaction_date,
    t.notes,
    t.user_id
FROM transactions t
JOIN products p ON t.product_id = p.product_id
ORDER BY t.transaction_date DESC;