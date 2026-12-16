from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product
from .forms import ProductForm
def staff_required(user):
    return user.is_superuser or user.role in ("ADMIN", "STAFF")
@login_required
def product_list(request):
    products = Product.objects.filter(is_active=True)
    return render(request, "products/list.html", {"products": products})
@login_required
@user_passes_test(staff_required)
def product_manage(request):
    products = Product.objects.all()
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product saved.")
        return redirect("product_manage")
    return render(request, "products/manage.html", {"products": products, "form": form})
@login_required
@user_passes_test(staff_required)
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("product_manage")
    return render(request, "products/edit.html", {"form": form, "product": product})
