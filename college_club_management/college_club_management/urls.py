"""
URL configuration for college_club_management project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from clubs import admin_views

urlpatterns = [
    # Custom admin views (must be BEFORE Django admin to take precedence)
    path('admin/dashboard/', admin_views.admin_dashboard, name='admin_view_dashboard'),
    path('admin/users/', admin_views.admin_users, name='admin_view_users'),
    path('admin/activities/', admin_views.admin_activities, name='admin_view_activities'),
    path('admin/participants/', admin_views.admin_participants, name='admin_view_participants'),
    path('admin/announcements/', admin_views.admin_announcements, name='admin_view_announcements'),
    path('admin/notifications/', admin_views.admin_notifications, name='admin_view_notifications'),
    path('admin/feedback/', admin_views.admin_feedback, name='admin_view_feedback'),
    path('admin/reports/', admin_views.admin_reports, name='admin_view_reports'),
    
    # Django admin (comes after custom admin views)
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', include('clubs.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
