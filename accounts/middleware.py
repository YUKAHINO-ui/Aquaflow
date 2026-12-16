from django.conf import settings
from django.db import connection
from django.http import HttpResponseForbidden

DB_ROLES = {
    "ADMIN": "aquaflow_admin",
    "STAFF": "aquaflow_staff",
    "DELIVERY_MAN": "aquaflow_delivery_man",
    "CUSTOMER": "aquaflow_customer",
}
# Login, registration and Django admin manage their own access.
EXEMPT_PREFIXES = ("/admin/", "/accounts/")


class DatabaseRoleMiddleware:
    """Run each request under the PostgreSQL role that matches user.role."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (not settings.DB_ROLES_ENABLED or connection.vendor != "postgresql"
                or request.path.startswith(EXEMPT_PREFIXES)
                or not request.user.is_authenticated):
            return self.get_response(request)

        role = "ADMIN" if request.user.is_superuser else request.user.role
        # An unknown role falls back to the least privileged one.
        db_role = DB_ROLES.get(role, DB_ROLES["CUSTOMER"])
        with connection.cursor() as cursor:
            cursor.execute(f"SET ROLE {db_role}")
        try:
            return self.get_response(request)
        finally:
            with connection.cursor() as cursor:
                cursor.execute("RESET ROLE")

    def process_exception(self, request, exception):
        # 42501 = PostgreSQL "insufficient_privilege"
        if getattr(exception.__cause__, "sqlstate", None) == "42501":
            return HttpResponseForbidden("Your role does not have permission to do this.")
        return None
