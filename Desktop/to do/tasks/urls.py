from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('tasks/', views.task_list_view, name='task_list'),
    path('tasks/add/', views.add_task_view, name='add_task'),
    path('tasks/<int:pk>/edit/', views.edit_task_view, name='edit_task'),
    path('tasks/<int:pk>/delete/', views.delete_task_view, name='delete_task'),
    path('tasks/<int:pk>/toggle/', views.toggle_task_complete, name='toggle_task_complete'),
]