from django.urls import path
from . import views
urlpatterns = [path("sales/", views.sales_report, name="sales_report"), path("audit/", views.audit_logs, name="audit_logs")]
