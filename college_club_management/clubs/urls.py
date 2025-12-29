from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    
    # Member Dashboard
    path('member/dashboard/', views.member_dashboard_view, name='member_dashboard'),
    
    # Admin Club Management (using 'manage' instead of 'admin' to avoid conflict)
    path('manage/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('manage/leaders/', views.manage_leaders_view, name='manage_leaders'),
    path('clubs/create/', views.create_club_view, name='create_club'),
    
    # Clubs
    path('clubs/', views.club_list_view, name='club_list'),
    path('clubs/<int:pk>/', views.club_detail_view, name='club_detail'),
    path('clubs/<int:pk>/profile/', views.club_profile_view, name='club_profile'),
    path('clubs/<int:pk>/join/', views.join_club_view, name='join_club'),
    path('clubs/<int:pk>/leave/', views.leave_club_view, name='leave_club'),
    path('clubs/<int:pk>/edit/', views.edit_club_view, name='edit_club'),
    path('clubs/<int:pk>/delete/', views.delete_club_view, name='delete_club'),
    
    # Leader Dashboard
    path('leader/dashboard/', views.leader_dashboard_view, name='leader_dashboard'),
    path('membership/<int:pk>/approve/', views.approve_membership_view, name='approve_membership'),
    path('membership/<int:pk>/reject/', views.reject_membership_view, name='reject_membership'),
    path('membership/<int:pk>/remove/', views.remove_member_view, name='remove_member'),
    
    # Leader Dashboard - Announcements
    path('leader/announcements/', views.all_leader_announcements_view, name='all_leader_announcements'),
    path('clubs/<int:club_pk>/leader/announcements/', views.leader_announcements_view, name='leader_announcements'),
    path('clubs/<int:club_pk>/leader/announcements/create/', views.create_leader_announcement_view, name='create_leader_announcement'),
    path('announcements/<int:pk>/edit/', views.edit_leader_announcement_view, name='edit_leader_announcement'),
    path('announcements/<int:pk>/delete/', views.delete_leader_announcement_view, name='delete_leader_announcement'),
    
    # Leader Dashboard - Feedback
    path('activities/<int:activity_pk>/leader/feedback/', views.leader_feedback_view, name='leader_feedback'),
    
    # Leader Dashboard - Reports
    path('activities/<int:activity_pk>/leader/reports/', views.leader_reports_view, name='leader_reports'),
    
    # Leader Dashboard - Notifications
    path('leader/notifications/', views.leader_notifications_view, name='leader_notifications'),
    path('notifications/<int:pk>/edit/', views.edit_notification_view, name='edit_notification'),
    path('notifications/<int:pk>/delete/', views.delete_notification_view, name='delete_notification'),
    path('notifications/<int:pk>/toggle-read/', views.toggle_notification_read_view, name='toggle_notification_read'),
    
    # Activities
    path('activities/', views.activity_list_view, name='activity_list'),
    path('activities/<int:pk>/', views.activity_detail_view, name='activity_detail'),
    path('activities/<int:pk>/join/', views.join_activity_view, name='join_activity'),
    path('activities/<int:pk>/leave/', views.leave_activity_view, name='leave_activity'),
    path('activities/<int:activity_pk>/feedback/', views.submit_activity_feedback_view, name='submit_activity_feedback'),
    path('clubs/<int:club_pk>/activities/create/', views.create_activity_view, name='create_activity'),
    path('activities/<int:pk>/edit/', views.edit_activity_view, name='edit_activity'),
    path('activities/<int:pk>/delete/', views.delete_activity_view, name='delete_activity'),
    
    # Announcements and Reports
    path('clubs/<int:club_pk>/announcements/create/', views.create_announcement_view, name='create_announcement'),
    path('activities/<int:activity_pk>/reports/create/', views.create_activity_report_view, name='create_activity_report'),
    path('reports/<int:pk>/edit/', views.edit_activity_report_view, name='edit_activity_report'),
    path('reports/<int:pk>/delete/', views.delete_activity_report_view, name='delete_activity_report'),
]
