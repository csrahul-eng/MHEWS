from django.urls import path
from . import hr_views, medical_views

urlpatterns = [
    # HR
    path('hr/', hr_views.hr_dashboard, name='hr_dashboard'),
    path('hr/flagged/', hr_views.hr_flagged, name='hr_flagged'),

    # Medical
    path('medical/', medical_views.medical_dashboard, name='medical_dashboard'),
    path('medical/alerts/', medical_views.medical_alerts, name='medical_alerts'),
    path('medical/employee/<int:user_id>/', medical_views.medical_employee_detail, name='medical_employee_detail'),
]
