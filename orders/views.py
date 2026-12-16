from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from .models import Order, OrderItem, Payment
from .forms import OrderForm, PaymentForm
from inventory.models import Inventory, StockMovement
from accounts.models import User
from deliveries.services import notify_order_delivered

def staff_required(user):
    return user.is_superuser or user.role in ("ADMIN", "STAFF")

@login_required
def order_list(request):
    if request.user.is_superuser or request.user.role in ("ADMIN", "STAFF"):
        orders = Order.objects.select_related("customer").all()
    else:
        orders = Order.objects.filter(customer=request.user)
    return render(request, "orders/list.html", {"orders": orders})

def can_order(user):
    # Delivery men may view orders but not place them.
    if user.role == "DELIVERY_MAN" and not user.is_superuser:
        raise PermissionDenied
    return True

@login_required
@user_passes_test(can_order)
def create_order(request):
    form = OrderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.cleaned_data["product"]
        qty = form.cleaned_data["quantity"]
        order_type = form.cleaned_data["order_type"]
        address = form.cleaned_data["delivery_address"]
        if order_type == "DELIVERY" and not (address or request.user.address):
            form.add_error("delivery_address", "Enter a delivery address.")
            return render(request, "orders/create.html", {"form": form})
        with transaction.atomic():
            stock = Inventory.objects.select_for_update().filter(product=product).first()
            if stock is None or stock.quantity < qty:
                form.add_error("quantity", "Not enough inventory available.")
                return render(request, "orders/create.html", {"form": form})
            total = product.price * qty
            order = Order.objects.create(
                customer=request.user, created_by=request.user,
                order_type=order_type, delivery_address=address or request.user.address,
                total=total, notes=form.cleaned_data["notes"]
            )
            OrderItem.objects.create(order=order, product=product, quantity=qty,
                                     unit_price=product.price, subtotal=total)
        messages.success(request, f"Order #{order.pk} placed. Staff will confirm it.")
        return redirect("order_list")
    return render(request, "orders/create.html", {"form": form})

@login_required
@user_passes_test(staff_required)
def update_order(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        status = request.POST.get("status")
        allowed = dict(Order.STATUS)
        if status in allowed:
            with transaction.atomic():
                order = Order.objects.select_for_update().get(pk=pk)
                if status == "DELIVERED" and order.payment_status != "PAID":
                    messages.error(request, "Record full payment before marking this order delivered.")
                    return redirect("order_list")
                # Deduct inventory once, when an order is confirmed.
                if status == "CONFIRMED" and order.status == "PENDING":
                    for item in order.items.select_related("product"):
                        stock = Inventory.objects.select_for_update().get(product=item.product)
                        if stock.quantity < item.quantity:
                            messages.error(request, f"Insufficient stock for {item.product.name}.")
                            return redirect("order_list")
                    for item in order.items.select_related("product"):
                        stock = Inventory.objects.select_for_update().get(product=item.product)
                        stock.quantity -= item.quantity
                        stock.save()
                        StockMovement.objects.create(product=item.product, quantity=-item.quantity,
                            movement_type="OUT", reason=f"Order #{order.pk}", performed_by=request.user)
                was_delivered = order.status == "DELIVERED"
                order.status = status
                order.save()
                if status == "DELIVERED" and not was_delivered:
                    notify_order_delivered(order)
            messages.success(request, "Order status updated.")
    return redirect("order_list")

@login_required
@user_passes_test(staff_required)
def record_payment(request, pk):
    order = get_object_or_404(Order, pk=pk)
    form = PaymentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        payment = form.save(commit=False)
        payment.order = order
        payment.received_by = request.user
        payment.save()
        paid = sum((p.amount for p in order.payments.all()), Decimal("0.00"))
        order.payment_status = "PAID" if paid >= order.total else "PARTIAL"
        order.save(update_fields=["payment_status", "updated_at"])
        messages.success(request, "Payment recorded.")
        return redirect("order_list")
    return render(request, "orders/payment.html", {"form": form, "order": order})
