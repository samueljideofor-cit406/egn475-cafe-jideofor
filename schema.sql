-- Café Calle Ocho Database
-- EGN475
-- Create tables and sample data

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS menu_items;
DROP TABLE IF EXISTS users;

-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('customer', 'staff'))
);

-- Menu items table
CREATE TABLE menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents > 0),
    available INTEGER NOT NULL DEFAULT 1
        CHECK (available IN (0, 1))
);

-- Customer orders table
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    customer TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'received'
        CHECK (status IN (
            'received',
            'preparing',
            'ready',
            'picked up'
        )),
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Order items table
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 20),
    price_cents INTEGER NOT NULL CHECK (price_cents > 0),
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (item_id) REFERENCES menu_items(id)
);

-- Insert sample menu items
INSERT INTO menu_items (name, category, price_cents)
VALUES
    ('Café con leche', 'Hot Drinks', 350),
    ('Cuban Espresso', 'Hot Drinks', 250),
    ('Guava Pastry', 'Bakery', 300),
    ('Ham Croquette', 'Snacks', 200),
    ('Cuban Sandwich', 'Sandwiches', 850),
    ('Chicken Empanada', 'Snacks', 450);

-- Insert sample customer orders
INSERT INTO orders (customer, status, notes)
VALUES
    ('Maria Rodriguez', 'received', ''),
    ('Carlos Martinez', 'preparing', ''),
    ('Ana Lopez', 'ready', ''),
    ('Daniel Garcia', 'picked up', '');

-- Insert items for each order
INSERT INTO order_items
    (order_id, item_id, quantity, price_cents)
VALUES
    (1, 1, 1, 350),
    (1, 3, 1, 300),
    (2, 5, 1, 850),
    (2, 2, 1, 250),
    (3, 6, 1, 450),
    (3, 4, 1, 200),
    (4, 5, 1, 850);
