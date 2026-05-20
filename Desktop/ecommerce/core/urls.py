from django.urls import path

from .views import SalesDashboardView

app_name = "core"

urlpatterns = [
    path("admin-dashboard/", SalesDashboardView.as_view(), name="admin_dashboard"),
]
