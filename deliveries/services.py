from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import OrderNotification


def notify_order_assigned(order, rider):
    OrderNotification.objects.create(
        recipient=rider,
        order=order,
        event=OrderNotification.EVENT_ORDER_ASSIGNED,
        message=f"You have been assigned to deliver order #{order.pk}.",
    )


def notify_order_delivered(order):
    user_model = get_user_model()
    recipients = set(
        user_model.objects.filter(
            (Q(role__in=("ADMIN", "STAFF")) | Q(is_superuser=True)),
            is_active=True,
        ).values_list("pk", flat=True)
    )
    recipients.add(order.customer_id)

    OrderNotification.objects.bulk_create(
        [
            OrderNotification(
                recipient_id=recipient_id,
                order=order,
                event=OrderNotification.EVENT_ORDER_DELIVERED,
                message=f"Order #{order.pk} has been delivered.",
            )
            for recipient_id in recipients
        ],
        ignore_conflicts=True,
    )
