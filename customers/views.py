from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.shortcuts import render
User = get_user_model()
def staff_required(user):
    return user.is_superuser or user.role in ("ADMIN", "STAFF")
@login_required
@user_passes_test(staff_required)
def customer_list(request):
    customers = User.objects.filter(role="CUSTOMER").order_by("last_name", "first_name")
    return render(request, "customers/list.html", {"customers": customers})
