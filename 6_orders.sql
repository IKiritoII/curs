DROP TABLE IF EXISTS orders;

CREATE TABLE orders (
  order_id int(10) unsigned NOT NULL AUTO_INCREMENT,
  order_number varchar(30) COLLATE utf8_unicode_ci NOT NULL,
  customer_id int(10) unsigned NOT NULL,
  created_at datetime NOT NULL,
  payment_status enum('очікує','оплачено','анульовано') COLLATE utf8_unicode_ci NOT NULL DEFAULT 'очікує',
  PRIMARY KEY (order_id),
  UNIQUE KEY uq_orders_number (order_number),
  KEY idx_orders_customer (customer_id),
  CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customer (customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO orders (order_number, customer_id, created_at, payment_status) VALUES
('ORD-2026-0001', 1, '2026-11-10 12:15:00', 'оплачено'),
('ORD-2026-0002', 2, '2026-11-12 18:40:00', 'очікує'),
('ORD-2026-0003', 4, '2026-11-15 09:05:00', 'анульовано');
