from django.urls import path
from . import views

urlpatterns = [
    # User registration and login
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Password reset
    path('password-reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', views.password_reset_done_view, name='password_reset_done'),
    path('password-reset/<uidb64>/<token>/', views.CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    
    # Club leader registration and login
    path('leader/register/', views.club_leader_register_view, name='leader_register'),
    path('leader/login/', views.leader_login_view, name='leader_login'),
    
    # User profile management
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
    
    # Admin leader application management
    path('admin/leader-applications/', views.leader_applications_view, name='leader_applications'),
    path('admin/leader-applications/<int:app_id>/approve/', views.approve_leader_application, name='approve_leader_application'),
    path('admin/leader-applications/<int:app_id>/reject/', views.reject_leader_application, name='reject_leader_application'),
]
