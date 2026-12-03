-- CET Cooperative Store : database setup
-- Run once:   mysql -u root -p < schema.sql
-- (or open this file in MySQL Workbench and press the lightning-bolt button)
-- Safe to run again: tables are only created if missing and sample items are
-- inserted with INSERT IGNORE, so nothing gets duplicated or wiped.

CREATE DATABASE IF NOT EXISTS cet_coop;
USE cet_coop;

-- 1) Stock listing -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS stock (
    item_id   INT AUTO_INCREMENT PRIMARY KEY,
    category  VARCHAR(30)   NOT NULL,           -- Books / Stationery / Calculators / Notebooks / Miscellaneous
    name      VARCHAR(100)  NOT NULL,
    note      VARCHAR(150)  NOT NULL DEFAULT '',
    price     DECIMAL(8,2)  NOT NULL CHECK (price >= 0),
    quantity  INT           NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    UNIQUE KEY uq_item (category, name),
    INDEX idx_category (category)
);

-- 2) One row per order placed ------------------------------------------------
CREATE TABLE IF NOT EXISTS orders (
    order_id    INT AUTO_INCREMENT PRIMARY KEY,
    customer    VARCHAR(100) NULL,               -- filled from the login module (NULL until login is merged)
    order_time  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total       DECIMAL(10,2) NOT NULL
);

-- 3) Items inside each order (an order can have many items) ------------------
CREATE TABLE IF NOT EXISTS order_items (
    order_id  INT          NOT NULL,
    item_id   INT          NOT NULL,
    qty       INT          NOT NULL CHECK (qty > 0),
    price     DECIMAL(8,2) NOT NULL,             -- price at the time of purchase
    PRIMARY KEY (order_id, item_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (item_id)  REFERENCES stock(item_id)
);

-- Sample data (replace with real stock any time) ------------------------------
INSERT IGNORE INTO stock (category, name, note, price, quantity) VALUES
('Books', 'Engineering Mathematics - I',  'B.S. Grewal',       450, 25),
('Books', 'Engineering Physics',          'M.N. Avadhanulu',   380, 18),
('Books', 'Basic Electrical Engineering', 'D.P. Kothari',      420, 3),
('Books', 'Programming in C',             'E. Balagurusamy',   350, 30),
('Books', 'Engineering Graphics',         'N.D. Bhatt',        300, 0),
('Books', 'Engineering Chemistry',        'Jain & Jain',       340, 12),

('Stationery', 'Ball Pen (Pack of 10)',   'Blue ink',                    60, 100),
('Stationery', 'Pencil Set',              'HB, 5 pcs',                   40, 80),
('Stationery', 'Geometry Box',            'Compass, divider, protractor', 120, 15),
('Stationery', 'Highlighters',            'Pack of 4',                   80, 0),
('Stationery', 'Stapler + Pins',          'Medium size',                 95, 20),

('Calculators', 'Casio fx-991ES Plus',    'Scientific, 417 functions',   1050, 8),
('Calculators', 'Casio fx-82MS',          'Scientific, 240 functions',    650, 4),
('Calculators', 'Basic Calculator',       '12 digit',                     250, 25),

('Notebooks', 'Long Notebook (200 pages)', 'Ruled',                      90, 150),
('Notebooks', 'Record Book',               'Unruled + ruled',           110, 60),
('Notebooks', 'Spiral Notebook',           'A4, 160 pages',             130, 2),
('Notebooks', 'Graph Book',                'Engineering graph sheets',  100, 40),

('Miscellaneous', 'Lab Coat',              'Cotton, size M',            320, 10),
('Miscellaneous', 'USB Pen Drive 32 GB',   'USB 3.0',                   450, 14),
('Miscellaneous', 'ID Card Holder',        'With lanyard',               50, 60),
('Miscellaneous', 'Sticky Notes',          'Pack of 5 pads',             70, 0);
