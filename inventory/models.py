from django.conf import settings
from django.db import models
from products.models import Product
class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.PROTECT, related_name="inventory")
    quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=10)
    updated_at = models.DateTimeField(auto_now=True)
    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold
    def __str__(self):
        return f"{self.product.name}: {self.quantity}"
class StockMovement(models.Model):
    TYPES = [("IN", "Stock In"), ("OUT", "Stock Out"), ("ADJUST", "Adjustment")]
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.IntegerField()
    movement_type = models.CharField(max_length=8, choices=TYPES)
    reason = models.CharField(max_length=200, blank=True)
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.product} {self.movement_type} {self.quantity}"
