from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import Order, Payment
from .forms import DeliveryAssignmentForm
from .models import Delivery, OrderNotification
from .services import notify_order_assigned, notify_order_delivered


def staff_or_driver(user):
    return user.is_superuser or user.role in ("ADMIN", "STAFF", "DELIVERY_MAN")


def delivery_man_required(user):
    return user.role == "DELIVERY_MAN"


def staff_required(user):
    return user.is_superuser or user.role in ("ADMIN", "STAFF")


@login_required
@user_passes_test(staff_or_driver)
def delivery_list(request):
    if request.user.role == "DELIVERY_MAN":
        deliveries = Delivery.objects.filter(assigned_to=request.user).select_related("order", "order__customer")
    else:
        deliveries = Delivery.objects.select_related("order", "assigned_to", "order__customer").all()
    context = {"deliveries": deliveries}
    if staff_required(request.user):
        context["assignment_form"] = DeliveryAssignmentForm()
    return render(request, "deliveries/list.html", context)


@login_required
@user_passes_test(staff_required)
def assign_delivery(request):
    form = DeliveryAssignmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            order = Order.objects.select_for_update().get(pk=form.cleaned_data["order"].pk)
            if order.order_type != "DELIVERY" or order.status not in ("READY", "OUT"):
                form.add_error("order", "Only ready or dispatched delivery orders can be assigned.")
            else:
                rider = form.cleaned_data["assigned_to"]
                delivery, created = Delivery.objects.select_for_update().get_or_create(
                    order=order,
                    defaults={"assigned_to": rider},
                )
                previous_rider_id = None if created else delivery.assigned_to_id
                if not created and previous_rider_id != rider.pk:
                    delivery.assigned_to = rider
                    delivery.save(update_fields=["assigned_to", "updated_at"])
                if previous_rider_id != rider.pk:
                    notify_order_assigned(order, rider)
                messages.success(request, f"Rider assigned to order #{order.pk}.")
                return redirect("delivery_list")

    deliveries = Delivery.objects.select_related("order", "assigned_to", "order__customer").all()
    return render(
        request,
        "deliveries/list.html",
        {"deliveries": deliveries, "assignment_form": form},
    )


@login_required
def notification_list(request):
    if request.method == "POST" and request.POST.get("action") == "mark_all_read":
        OrderNotification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        messages.success(request, "Notifications marked as read.")
        return redirect("notification_list")

    notifications = OrderNotification.objects.filter(recipient=request.user).select_related("order")
    return render(request, "deliveries/notifications.html", {"notifications": notifications})


@login_required
@user_passes_test(delivery_man_required)
def accept_delivery_payment(request, order_pk):
    if request.method != "POST":
        return redirect("delivery_list")

    with transaction.atomic():
        get_object_or_404(
            Delivery.objects.select_for_update(),
            order_id=order_pk,
            assigned_to=request.user,
        )
        order = Order.objects.select_for_update().get(pk=order_pk)
        if order.status != "OUT":
            messages.error(request, "Payment can only be accepted for an order out for delivery.")
        else:
            paid = order.payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
            remaining_balance = max(order.total - paid, Decimal("0.00"))
            if remaining_balance == 0:
                order.payment_status = "PAID"
                order.save(update_fields=["payment_status", "updated_at"])
                messages.info(request, "This order is already fully paid.")
            else:
                Payment.objects.create(
                    order=order,
                    amount=remaining_balance,
                    method="CASH",
                    received_by=request.user,
                )
                order.payment_status = "PAID"
                order.save(update_fields=["payment_status", "updated_at"])
                messages.success(
                    request,
                    f"Cash payment of ₱{remaining_balance:.2f} recorded for order #{order.pk}.",
                )
    return redirect("delivery_list")


@login_required
@user_passes_test(delivery_man_required)
def mark_delivered(request, order_pk):
    if request.method != "POST":
        return redirect("delivery_list")

    with transaction.atomic():
        get_object_or_404(
            Delivery.objects.select_for_update(),
            order_id=order_pk,
            assigned_to=request.user,
        )
        order = Order.objects.select_for_update().get(pk=order_pk)
        if order.status != "OUT":
            messages.error(request, "Only orders out for delivery can be marked delivered.")
        elif order.payment_status != "PAID":
            messages.error(request, "Record full payment before marking this order delivered.")
        else:
            order.status = "DELIVERED"
            order.save(update_fields=["status", "updated_at"])
            notify_order_delivered(order)
            messages.success(request, f"Order #{order.pk} marked as delivered.")
    return redirect("delivery_list")
