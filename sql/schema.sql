-- SQL Schema definition for E-Commerce Customer Order Analytics
-- Create Departments lookup table
CREATE TABLE IF NOT EXISTS departments (
    department_id INT PRIMARY KEY,
    department VARCHAR(100) NOT NULL
);

-- Create Aisles lookup table
CREATE TABLE IF NOT EXISTS aisles (
    aisle_id INT PRIMARY KEY,
    aisle VARCHAR(100) NOT NULL
);

-- Create Products lookup table
CREATE TABLE IF NOT EXISTS products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    aisle_id INT,
    department_id INT,
    FOREIGN KEY (aisle_id) REFERENCES aisles(aisle_id),
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

-- Create Orders fact table
CREATE TABLE IF NOT EXISTS orders (
    order_id INT PRIMARY KEY,
    user_id INT NOT NULL,
    eval_set VARCHAR(20) NOT NULL,
    order_number INT NOT NULL,
    order_dow INT NOT NULL, -- 0 to 6 (typically 0=Sunday)
    order_hour_of_day INT NOT NULL, -- 0 to 23
    days_since_prior_order DECIMAL(4,1) NULL, -- Can be null for order_number = 1
    INDEX (user_id)
);

-- Create Order Products fact/details table
CREATE TABLE IF NOT EXISTS order_products (
    order_id INT,
    product_id INT,
    add_to_cart_order INT NOT NULL,
    reordered INT NOT NULL CHECK (reordered IN (0, 1)),
    PRIMARY KEY (order_id, product_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
