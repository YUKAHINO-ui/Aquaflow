from django.urls import path
from . import views

urlpatterns = [
    path("", views.delivery_list, name="delivery_list"),
    path("assign/", views.assign_delivery, name="assign_delivery"),
    path("notifications/", views.notification_list, name="notification_list"),
    path("<int:order_pk>/payment/accept/", views.accept_delivery_payment, name="accept_delivery_payment"),
    path("<int:order_pk>/delivered/", views.mark_delivered, name="mark_delivered"),
]
