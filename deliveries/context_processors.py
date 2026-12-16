from .models import OrderNotification


def notification_context(request):
    unread_count = 0
    if request.user.is_authenticated:
        unread_count = OrderNotification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
    return {"unread_notification_count": unread_count}
