import json
from .models import AuditLog

def log_action(request, action, table_name, record_id="", old_value=None, new_value=None):
    # Store only relevant, non-secret values. Never log passwords or authentication tokens.
    ip = request.META.get("REMOTE_ADDR")
    AuditLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        action=action, table_name=table_name, record_id=str(record_id),
        old_value=json.dumps(old_value, default=str) if old_value is not None else "",
        new_value=json.dumps(new_value, default=str) if new_value is not None else "",
        ip_address=ip,
    )
