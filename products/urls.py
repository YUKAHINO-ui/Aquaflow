from django.urls import path
from . import views
urlpatterns = [
    path("", views.product_list, name="product_list"),
    path("manage/", views.product_manage, name="product_manage"),
    path("<int:pk>/edit/", views.product_edit, name="product_edit"),
]
