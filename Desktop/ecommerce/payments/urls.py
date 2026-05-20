from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("<int:order_id>/", views.start, name="start"),
    path("<int:order_id>/success/", views.success, name="success"),
    path("<int:order_id>/failure/", views.failure, name="failure"),
]
