from django.conf import settings
from django.db import models
from products.models import Product
class Order(models.Model):
    STATUS = [
        ("PENDING", "Pending"), ("CONFIRMED", "Confirmed"), ("PREPARING", "Preparing"),
        ("READY", "Ready for Pickup"), ("OUT", "Out for Delivery"),
        ("DELIVERED", "Delivered"), ("CANCELLED", "Cancelled"),
    ]
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="created_orders")
    order_type = models.CharField(max_length=10, choices=[("PICKUP", "Pickup"), ("DELIVERY", "Delivery")], default="PICKUP")
    delivery_address = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default="PENDING")
    payment_status = models.CharField(max_length=10, choices=[("UNPAID", "Unpaid"), ("PAID", "Paid"), ("PARTIAL", "Partial")], default="UNPAID")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["-created_at"]
    def __str__(self):
        return f"Order #{self.pk}"
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
class Payment(models.Model):
    METHOD = [("CASH", "Cash")]
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=10, choices=METHOD, default="CASH")
    reference_number = models.CharField(max_length=100, blank=True)
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    paid_at = models.DateTimeField(auto_now_add=True)
