from django.contrib import admin
from django.urls import path, include
from accounts.views import home, dashboard

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("dashboard/", dashboard, name="dashboard"),
    path("accounts/", include("accounts.urls")),
    path("customers/", include("customers.urls")),
    path("products/", include("products.urls")),
    path("inventory/", include("inventory.urls")),
    path("orders/", include("orders.urls")),
    path("deliveries/", include("deliveries.urls")),
    path("reports/", include("reports.urls")),
]
