from django.conf import settings
from django.db import models
from django.db.models import Q
from orders.models import Order
class Delivery(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="delivery")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    delivery_notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"Delivery for {self.order}"


class OrderNotification(models.Model):
    EVENT_ORDER_ASSIGNED = "ORDER_ASSIGNED"
    EVENT_ORDER_DELIVERED = "ORDER_DELIVERED"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="order_notifications"
    )
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="notifications")
    event = models.CharField(max_length=32, default=EVENT_ORDER_DELIVERED)
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["recipient", "order", "event"],
                condition=Q(event="ORDER_DELIVERED"),
                name="unique_order_notification_per_recipient_event",
            )
        ]

    def __str__(self):
        return self.message
