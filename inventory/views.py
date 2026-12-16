from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.shortcuts import render, redirect
from .models import Inventory, StockMovement
from .forms import StockMovementForm
from products.models import Product
def staff_required(user):
    return user.is_superuser or user.role in ("ADMIN", "STAFF")
@login_required
@user_passes_test(staff_required)
def inventory_list(request):
    products = Product.objects.all()
    inventory_by_product = {
        stock.product_id: stock
        for stock in Inventory.objects.filter(product__in=products)
    }
    items = [
        {"product": product, "inventory": inventory_by_product.get(product.pk)}
        for product in products
    ]
    return render(request, "inventory/list.html", {"items": items})
@login_required
@user_passes_test(staff_required)
def stock_movement(request):
    form = StockMovementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        movement = form.save(commit=False)
        movement.performed_by = request.user
        with transaction.atomic():
            stock, _ = Inventory.objects.select_for_update().get_or_create(product=movement.product)
            if movement.movement_type == "IN":
                stock.quantity += abs(movement.quantity)
            elif movement.movement_type == "OUT":
                if stock.quantity < abs(movement.quantity):
                    form.add_error("quantity", "Not enough stock.")
                    return render(request, "inventory/movement.html", {"form": form})
                stock.quantity -= abs(movement.quantity)
            else:
                stock.quantity = max(0, movement.quantity)
            movement.save()
            stock.save()
        messages.success(request, "Inventory updated.")
        return redirect("inventory_list")
    return render(request, "inventory/movement.html", {"form": form})
