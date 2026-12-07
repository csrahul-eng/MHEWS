from django.urls import path
from . import views

urlpatterns = [
    path('checkin/', views.checkin_view, name='employee_checkin'),
    path('me/', views.me_view, name='employee_me'),
]
