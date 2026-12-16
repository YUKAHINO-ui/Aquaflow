from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Count
from django.shortcuts import render
from django.utils import timezone
from orders.models import Order
from .models import AuditLog
def admin_required(user):
    return user.is_superuser or user.role == "ADMIN"
@login_required
@user_passes_test(admin_required)
def sales_report(request):
    orders = Order.objects.filter(payment_status="PAID").select_related("customer")
    summary = orders.aggregate(total_sales=Sum("total"), order_count=Count("id"))
    return render(request, "reports/sales.html", {"orders": orders[:100], "summary": summary})
@login_required
@user_passes_test(admin_required)
def audit_logs(request):
    logs = AuditLog.objects.select_related("user").all()[:200]
    return render(request, "reports/audit.html", {"logs": logs})
