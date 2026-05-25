-- Food Ordering System - MySQL Schema
-- Run: mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS food_ordering_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE food_ordering_db;

-- Users
CREATE TABLE IF NOT EXISTS users (
  id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  username      VARCHAR(50)  NOT NULL UNIQUE,
  email         VARCHAR(100) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Menu items
CREATE TABLE IF NOT EXISTS menu_items (
  id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name        VARCHAR(100) NOT NULL,
  description TEXT,
  price       DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
  category    VARCHAR(50)  NOT NULL,
  available   TINYINT(1)   NOT NULL DEFAULT 1,
  created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Orders
CREATE TABLE IF NOT EXISTS orders (
  id           INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id      INT UNSIGNED NOT NULL,
  total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (total_amount >= 0),
  status       ENUM('pending', 'confirmed', 'completed', 'cancelled')
               NOT NULL DEFAULT 'pending',
  created_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_orders_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Order line items
CREATE TABLE IF NOT EXISTS order_items (
  id           INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  order_id     INT UNSIGNED NOT NULL,
  menu_item_id INT UNSIGNED NOT NULL,
  quantity     INT UNSIGNED NOT NULL CHECK (quantity > 0),
  unit_price   DECIMAL(10, 2) NOT NULL CHECK (unit_price >= 0),
  CONSTRAINT fk_order_items_order
    FOREIGN KEY (order_id) REFERENCES orders(id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_order_items_menu
    FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT uq_order_menu UNIQUE (order_id, menu_item_id)
) ENGINE=InnoDB;

CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_menu_category ON menu_items(category);

-- Sample menu (optional seed)
INSERT INTO menu_items (name, description, price, category) VALUES
  ('Margherita Pizza', 'Classic tomato, mozzarella, basil', 12.99, 'Pizza'),
  ('Pepperoni Pizza', 'Spicy pepperoni with extra cheese', 14.99, 'Pizza'),
  ('Caesar Salad', 'Romaine, parmesan, croutons, Caesar dressing', 8.49, 'Salad'),
  ('Grilled Chicken Burger', 'Juicy patty with lettuce and mayo', 11.49, 'Burger'),
  ('Veggie Wrap', 'Grilled vegetables in whole wheat wrap', 9.99, 'Wrap'),
  ('Chocolate Brownie', 'Warm fudge brownie with ice cream', 5.99, 'Dessert'),
  ('Iced Latte', 'Espresso over ice with milk', 4.49, 'Beverage'),
  ('Lemonade', 'Fresh squeezed lemonade', 3.49, 'Beverage')
ON DUPLICATE KEY UPDATE name = name;
