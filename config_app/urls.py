from django.urls import path
from . import views

urlpatterns = [
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/groups/', views.admin_groups, name='admin_groups'),
    path('admin/settings/', views.admin_settings, name='admin_settings'),
]
