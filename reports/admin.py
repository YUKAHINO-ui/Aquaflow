from django.contrib import admin
from .models import AuditLog
@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "user", "action", "table_name", "record_id", "ip_address")
    list_filter = ("action", "table_name", "timestamp")
    search_fields = ("user__username", "record_id", "action")
    readonly_fields = ("user", "action", "table_name", "record_id", "old_value", "new_value", "ip_address", "timestamp")
