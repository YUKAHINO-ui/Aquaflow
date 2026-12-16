import os

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from inventory.models import Inventory
from products.models import Product


class Command(BaseCommand):
    help = "Create demo users and starter inventory data."

    @transaction.atomic
    def handle(self, *args, **options):
        users = [
            (
                os.getenv("DEMO_ADMIN_USERNAME", "admin"),
                os.getenv("DEMO_ADMIN_PASSWORD", "admin123"),
                "ADMIN",
                True,
            ),
            ("staff", "staff123", "STAFF", True),
            ("driver", "driver123", "DELIVERY_MAN", False),
            ("customer", "customer123", "CUSTOMER", False),
        ]

        for username, password, role, is_staff in users:
            user, created = User.objects.get_or_create(username=username)
            user.role = role
            user.is_staff = is_staff
            user.is_superuser = role == "ADMIN"
            user.is_active = True
            user.set_password(password)
            user.save()

        products = [
            ("Purified Water 5L", "Purified drinking water", "5.00", "45.00", 100),
            ("Purified Water 18L", "Purified drinking water", "18.90", "75.00", 80),
            ("Mineral Water 500ml", "Mineral drinking water", "0.50", "20.00", 200),
        ]

        for name, description, size, price, quantity in products:
            product, _ = Product.objects.update_or_create(
                name=name,
                defaults={
                    "description": description,
                    "size_liters": size,
                    "price": price,
                    "is_active": True,
                },
            )
            Inventory.objects.update_or_create(
                product=product,
                defaults={"quantity": quantity, "low_stock_threshold": 10},
            )

        self.stdout.write(self.style.SUCCESS(
            "Demo data created: admin/admin123, staff/staff123, "
            "driver/driver123, customer/customer123"
        ))
