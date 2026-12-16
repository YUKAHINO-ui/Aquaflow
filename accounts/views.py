from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.db.models import Sum
from django.utils import timezone
from .forms import CustomerRegistrationForm
from .models import User
from orders.models import Order, Payment

def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "home.html")

def register(request):
    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your customer account has been created.")
            return redirect("dashboard")
    else:
        form = CustomerRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})

@login_required
def dashboard(request):
    user = request.user
    today = timezone.localdate()
    if user.is_superuser or user.role in ("ADMIN", "STAFF"):
        daily_paid_orders = Order.objects.filter(
            created_at__date=today, payment_status="PAID"
        ).count()
        daily_income = Payment.objects.filter(
            paid_at__date=today
        ).aggregate(v=Sum("amount"))["v"] or 0
        daily_metrics = {
            "today_paid_orders": daily_paid_orders,
            "today_income": daily_income,
        }
    if user.is_superuser or user.role == "ADMIN":
        context = {
            "total_customers": User.objects.filter(role="CUSTOMER").count(),
            "total_orders": Order.objects.count(),
            **daily_metrics,
            "pending_orders": Order.objects.filter(status="PENDING").count(),
            "recent_orders": Order.objects.select_related("customer").order_by("-created_at")[:8],
            "dashboard_role": "Admin",
        }
    elif user.role == "STAFF":
        context = {
            "recent_orders": Order.objects.select_related("customer").order_by("-created_at")[:10],
            **daily_metrics,
            "pending_orders": Order.objects.filter(status="PENDING").count(),
            "dashboard_role": "Staff",
        }
    elif user.role == "DELIVERY_MAN":
        context = {"deliveries": Order.objects.filter(delivery__assigned_to=user).select_related("customer").order_by("-created_at"),
                   "dashboard_role": "Delivery Man"}
    else:
        context = {"my_orders": Order.objects.filter(customer=user).order_by("-created_at")[:10], "dashboard_role": "Customer"}
    return render(request, "dashboard.html", context)
