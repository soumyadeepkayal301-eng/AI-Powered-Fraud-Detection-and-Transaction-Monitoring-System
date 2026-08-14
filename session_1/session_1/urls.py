# Top-level URL configuration for the session_1 Django project
from django.contrib import admin
from django.urls import path, include
from accounts.views import dashboard_view, config_view, rules_view, report_view

urlpatterns = [
    path('admin/', admin.site.urls),          # Django's built-in admin
    path('accounts/', include('accounts.urls')),  # Login, signup, and related auth URLs
    path('dashboard/', dashboard_view, name='dashboard'),  # Dashboard page with charts
    path('report/', report_view, name='report'),     # Alert reports page
    path('config/', config_view, name='config'),     # Configuration/settings page
    path('rules/', rules_view, name='rules'),        # Rule management page
    path('', dashboard_view, name='home'),           # Bare path sends users to the dashboard
]