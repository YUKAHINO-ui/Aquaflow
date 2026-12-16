from django.contrib import admin
from .models import Order, OrderItem, Payment
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "total", "status", "payment_status", "created_at")
    list_filter = ("status", "payment_status", "order_type")
    search_fields = ("customer__username", "customer__first_name", "customer__last_name")
    inlines = [OrderItemInline]
admin.site.register(Payment)
