from django.urls import path
from . import views
urlpatterns = [
    path("", views.order_list, name="order_list"),
    path("create/", views.create_order, name="create_order"),
    path("<int:pk>/update/", views.update_order, name="update_order"),
    path("<int:pk>/payment/", views.record_payment, name="record_payment"),
]
