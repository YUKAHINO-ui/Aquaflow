-- AquaFlow database roles. PostgreSQL only; safe to run more than once.
-- Run after migrations: python manage.py apply_roles

-- 1. Create one group role for each value of accounts_user.role.
DO $$
DECLARE r text;
BEGIN
  FOREACH r IN ARRAY ARRAY['aquaflow_admin','aquaflow_staff','aquaflow_delivery_man','aquaflow_customer'] LOOP
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
      EXECUTE format('CREATE ROLE %I NOLOGIN', r);
    END IF;
    -- Lets the Django connection switch into the role with SET ROLE.
    EXECUTE format('GRANT %I TO CURRENT_USER', r);
  END LOOP;
END $$;

-- 2. REVOKE everything first, so removed privileges do not linger.
REVOKE ALL ON ALL TABLES IN SCHEMA public
  FROM aquaflow_admin, aquaflow_staff, aquaflow_delivery_man, aquaflow_customer;
GRANT USAGE ON SCHEMA public
  TO aquaflow_admin, aquaflow_staff, aquaflow_delivery_man, aquaflow_customer;

-- 3. Shared by all roles. Audit logs can be added but never changed or deleted.
GRANT SELECT ON accounts_user, products_product, orders_order
  TO aquaflow_admin, aquaflow_staff, aquaflow_delivery_man, aquaflow_customer;
GRANT INSERT, SELECT (id) ON reports_auditlog
  TO aquaflow_admin, aquaflow_staff, aquaflow_delivery_man, aquaflow_customer;

-- 4. Customer: place orders. UPDATE (updated_at) only allows locking the
--    stock row during checkout; it cannot change the quantity.
GRANT INSERT ON orders_order TO aquaflow_customer;
GRANT SELECT, INSERT ON orders_orderitem TO aquaflow_customer;
GRANT SELECT, UPDATE (updated_at) ON inventory_inventory TO aquaflow_customer;

-- 5. Delivery man: accept payment and mark assigned orders delivered.
GRANT SELECT ON deliveries_delivery, orders_orderitem TO aquaflow_delivery_man;
GRANT UPDATE (updated_at) ON deliveries_delivery TO aquaflow_delivery_man;
GRANT UPDATE (status, payment_status, updated_at) ON orders_order TO aquaflow_delivery_man;
GRANT SELECT, INSERT ON orders_payment TO aquaflow_delivery_man;

-- 6. Staff: daily operations, no DELETE and no reading audit logs.
GRANT INSERT, UPDATE ON products_product, orders_order TO aquaflow_staff;
GRANT SELECT, INSERT, UPDATE ON orders_orderitem, inventory_inventory,
  deliveries_delivery, customers_customernote TO aquaflow_staff;
GRANT SELECT, INSERT ON orders_payment, inventory_stockmovement TO aquaflow_staff;

-- 7. Admin: full control of business tables.
GRANT SELECT, INSERT, UPDATE, DELETE ON products_product, orders_order, orders_orderitem,
  orders_payment, inventory_inventory, inventory_stockmovement,
  deliveries_delivery, customers_customernote TO aquaflow_admin;
GRANT INSERT, UPDATE ON accounts_user TO aquaflow_admin;
GRANT SELECT ON reports_auditlog TO aquaflow_admin;

-- 8. All roles can read their own in-app notifications; delivery completion
--    creates notifications for customers, staff, and admins.
GRANT SELECT, INSERT ON deliveries_ordernotification
  TO aquaflow_admin, aquaflow_staff, aquaflow_delivery_man, aquaflow_customer;
GRANT UPDATE (is_read) ON deliveries_ordernotification
  TO aquaflow_admin, aquaflow_staff, aquaflow_delivery_man, aquaflow_customer;
GRANT USAGE, SELECT ON SEQUENCE orders_payment_id_seq, deliveries_ordernotification_id_seq
  TO aquaflow_admin, aquaflow_staff, aquaflow_delivery_man, aquaflow_customer;
