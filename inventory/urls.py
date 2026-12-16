from django.urls import path
from . import views
urlpatterns = [path("", views.inventory_list, name="inventory_list"), path("movement/", views.stock_movement, name="stock_movement")]
