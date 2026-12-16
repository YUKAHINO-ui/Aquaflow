# AquaFlow — Django Water Refilling Station Management System

A starter academic project with customer registration, role-based dashboards, product catalog, orders, payments, inventory movements, deliveries, sales reports, and an audit-log model.

## Important project notes

- The project defaults to SQLite so it can run immediately on a beginner's computer.
- PostgreSQL is supported by changing `.env` settings (see below).
- This is a functional starter/MVP, not a production-certified payment or delivery platform.
- Customer self-registration creates CUSTOMER accounts only.
- Create admin/staff/delivery accounts through Django admin or a controlled management process.
- Staff can assign active delivery riders to ready or dispatched delivery orders from the Deliveries page; the rider receives an in-app notification.
- Assigned delivery men can accept cash on an order out for delivery; this records the remaining balance immediately. They can then mark the fully paid order as delivered. Customers, staff, and admins receive in-app notifications when an order is delivered.
- The audit-log model and audit viewer are included. Call `reports.audit.log_action()` from sensitive create/update/delete operations to record application-level events. Do not log passwords, tokens, or other secrets.
- Inventory is deducted when staff changes an order from Pending to Confirmed. Confirmed orders are not deducted a second time.
- The initial order form supports one product per order; extend it to a multi-item cart if your instructor requires it.
- The SQL file contains examples; test optional SQL against your PostgreSQL database before presenting.

## 1. Create and activate a virtual environment (Windows PowerShell)

```powershell
py -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\Activate.ps1
```

CMD activation:
```cmd
venv\Scripts\activate
```

## 2. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Configure environment

Copy `.env.example` to `.env` and edit it if needed. The settings automatically load values from `.env` using `python-dotenv`.

For the simplest first run, keep `DB_ENGINE=sqlite`.

For PostgreSQL:
1. Create a database named `aquaflow`.
2. Set `DB_ENGINE=postgres`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT`.
3. Ensure PostgreSQL is running.

## 4. Create database tables

```powershell
python manage.py makemigrations accounts customers products inventory orders deliveries reports
python manage.py migrate
```

## 5. Create admin account and run

```powershell
python manage.py createsuperuser
python manage.py runserver
```

Open:
- Main site: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## 6. First-time setup

1. Log in to `/admin/` using your superuser.
2. Create Products.
3. Create Inventory records for each product (or use Inventory > Record stock movement after logging in as Admin/Staff).
4. Create staff and delivery users from Accounts > Users. Assign the correct role. For staff access to protected Django admin pages, also enable `is_staff`.
5. Register a customer from the public home page.
6. Customer places an order.
7. Staff confirms the order; stock is deducted.
8. Staff records payment.
9. Admin can inspect sales reports and audit logs.

## Roles and GRANT / REVOKE

Every user has a `role`: `ADMIN`, `STAFF`, `DELIVERY_MAN` or `CUSTOMER`.
`database/roles_grant_revoke.sql` creates one PostgreSQL role for each and grants or revokes table privileges. SQLite has no GRANT/REVOKE.

1. `python manage.py makemigrations accounts`
2. `python manage.py migrate`
3. `python manage.py apply_roles` (also renames old `DELIVERY` users and sets superusers to `ADMIN`)
4. For PostgreSQL, set `DB_ROLES_ENABLED=True` in `.env` and restart the server.

The database user in `.env` needs permission to create roles (the `postgres` user has it).
Run `apply_roles` again after adding tables or editing the SQL file.

Limits: `/admin/` and `/accounts/` pages and anonymous visitors run with the normal database user.
Privileges are per table, so limiting customers to their own orders is still done by the Django views.

## 7. Useful commands

```powershell
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Stop the server with `CTRL+C`.

## 8. Suggested next improvements

- Multi-product shopping cart and order item editing.
- Delivery assignment form and driver status update workflow.
- Complete application audit logging wired into all critical actions.
- Receipt printing/export.
- PostgreSQL trigger/function implementation and automated tests.
- Automated tests for permissions, stock concurrency, and payment validation.
- Production deployment with HTTPS, secure secrets, backups, and DEBUG=False.
