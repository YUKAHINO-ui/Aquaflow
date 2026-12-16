-- OPTIONAL PostgreSQL examples for the IT313 presentation.
-- Apply only after Django migrations have created the tables.
-- Django's default table names below assume app/model names in this project.

-- 1. View: paid sales summary by date.
CREATE OR REPLACE VIEW reports_daily_paid_sales AS
SELECT DATE(created_at) AS sales_date, COUNT(*) AS paid_orders, SUM(total) AS total_sales
FROM orders_order
WHERE payment_status = 'PAID'
GROUP BY DATE(created_at);

-- 2. Indexes for common lookup/report filters.
CREATE INDEX IF NOT EXISTS idx_orders_status_created ON orders_order(status, created_at);
CREATE INDEX IF NOT EXISTS idx_orders_customer_created ON orders_order(customer_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON reports_auditlog(timestamp DESC);

-- 3. Example query with JOIN.
SELECT u.username, o.id AS order_id, o.created_at, o.total, o.status
FROM orders_order o
JOIN accounts_user u ON u.id = o.customer_id
ORDER BY o.created_at DESC;

-- 4. Example subquery: products whose unit price is above the average.
SELECT name, price
FROM products_product
WHERE price > (SELECT AVG(price) FROM products_product);

-- Note: Inventory deductions are implemented in Django using transaction.atomic()
-- and SELECT ... FOR UPDATE. Review concurrency and test in PostgreSQL.
-- Production-grade database triggers/functions should be added and tested
-- against your final PostgreSQL schema before deployment.
