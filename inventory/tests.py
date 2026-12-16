from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from products.models import Product


class InventoryListTests(TestCase):
    def test_inventory_list_shows_products_without_stock_records(self):
        user = get_user_model().objects.create_user(
            username="inventory-admin",
            password="test-password",
            role="ADMIN",
        )
        self.client.force_login(user)
        Product.objects.create(name="Water Jug", price="25.00")

        response = self.client.get(reverse("inventory_list"))

        self.assertContains(response, "Water Jug")
        self.assertContains(response, "Add new product")
        self.assertContains(response, reverse("product_manage"))
        self.assertContains(response, "Not stocked")
        self.assertContains(response, "<td>0</td>", html=True)
