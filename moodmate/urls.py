from django.contrib import admin
from django.urls import path, include
from accounts.views import login_view

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', login_view, name='home'),
    path('', include('accounts.urls')),
    path('', include('checkin.urls')),
    path('', include('alerts.urls')),
    path('', include('dashboards.urls')),
    path('', include('config_app.urls')),
]
