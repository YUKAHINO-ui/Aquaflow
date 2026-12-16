from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection, transaction

from accounts.models import User


class Command(BaseCommand):
    help = "Update user roles and apply PostgreSQL GRANT/REVOKE rules."

    @transaction.atomic
    def handle(self, *args, **options):
        User.objects.filter(role="DELIVERY").update(role="DELIVERY_MAN")
        User.objects.filter(is_superuser=True).update(role="ADMIN")

        if connection.vendor != "postgresql":
            self.stdout.write("User roles updated. GRANT/REVOKE skipped: it needs PostgreSQL.")
            return

        sql = (settings.BASE_DIR / "database" / "roles_grant_revoke.sql").read_text(encoding="utf-8")
        with connection.cursor() as cursor:
            cursor.execute(sql)
        self.stdout.write(self.style.SUCCESS("Database roles and privileges applied."))
