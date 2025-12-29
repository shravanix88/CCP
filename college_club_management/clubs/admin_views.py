from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from accounts.models import User, LeaderApplication
from .models import Club, Activity, ActivityParticipant, ClubMembership, Announcement, Notification, Feedback


def admin_required(view_func):
    """Decorator to ensure only admins can access the view"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login first.')
            return redirect('login')
        
        # Check if user is superuser or has admin role
        if not (request.user.is_superuser or request.user.role == 'admin'):
            messages.error(request, 'You do not have permission to access this page. Admin access required.')
            return redirect('home')
        
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@admin_required
def admin_dashboard(request):
    """Main admin dashboard with analytics overview"""
    
    # User Statistics
    total_users = User.objects.count()
    total_leaders = User.objects.filter(role='leader').count()
    total_members = User.objects.filter(role='member').count()
    pending_applications = LeaderApplication.objects.filter(status='pending').count()
    
    # Club Statistics
    total_clubs = Club.objects.count()
    active_clubs = Club.objects.filter(is_active=True).count()
    clubs_with_members = Club.objects.annotate(member_count=Count('memberships', filter=Q(memberships__status='approved'))).filter(member_count__gt=0).count()
    
    # Activity Statistics
    total_activities = Activity.objects.count()
    upcoming_activities = Activity.objects.filter(date__gte=timezone.now(), is_active=True).count()
    past_activities = Activity.objects.filter(date__lt=timezone.now()).count()
    total_participants = ActivityParticipant.objects.count()
    
    # Recent Activity
    recent_clubs = Club.objects.all().order_by('-created_at')[:5]
    recent_activities = Activity.objects.all().order_by('-created_at')[:5]
    recent_feedback = Feedback.objects.all().order_by('-created_at')[:5]
    
    # Today's Statistics
    today = timezone.now().date()
    today_signups = User.objects.filter(date_joined__date=today).count()
    today_activities = Activity.objects.filter(date=today).count()
    
    context = {
        'total_users': total_users,
        'total_leaders': total_leaders,
        'total_members': total_members,
        'pending_applications': pending_applications,
        'total_clubs': total_clubs,
        'active_clubs': active_clubs,
        'clubs_with_members': clubs_with_members,
        'total_activities': total_activities,
        'upcoming_activities': upcoming_activities,
        'past_activities': past_activities,
        'total_participants': total_participants,
        'recent_clubs': recent_clubs,
        'recent_activities': recent_activities,
        'recent_feedback': recent_feedback,
        'today_signups': today_signups,
        'today_activities': today_activities,
    }
    
    return render(request, 'admin/dashboard.html', context)


@login_required
@admin_required
def admin_activities(request):
    """View all activities (read-only)"""
    activities = Activity.objects.all().select_related('club', 'created_by').prefetch_related('participants')
    
    # Filtering
    filter_type = request.GET.get('filter', 'all')
    if filter_type == 'active':
        activities = activities.filter(is_active=True)
    elif filter_type == 'inactive':
        activities = activities.filter(is_active=False)
    elif filter_type == 'upcoming':
        activities = activities.filter(date__gte=timezone.now())
    elif filter_type == 'past':
        activities = activities.filter(date__lt=timezone.now())
    
    # Search
    search = request.GET.get('search', '')
    if search:
        activities = activities.filter(Q(title__icontains=search) | Q(description__icontains=search))
    
    # Ordering
    activities = activities.order_by('-created_at')
    
    context = {
        'activities': activities,
        'filter_type': filter_type,
        'search': search,
    }
    
    return render(request, 'admin/activities.html', context)


@login_required
@admin_required
def admin_participants(request):
    """View all activity participants (read-only)"""
    participants = ActivityParticipant.objects.all().select_related('activity', 'user', 'activity__club')
    
    # Filter by activity
    activity_id = request.GET.get('activity')
    if activity_id:
        participants = participants.filter(activity_id=activity_id)
    
    # Filter by club
    club_id = request.GET.get('club')
    if club_id:
        participants = participants.filter(activity__club_id=club_id)
    
    # Search
    search = request.GET.get('search', '')
    if search:
        participants = participants.filter(Q(user__username__icontains=search) | Q(user__email__icontains=search))
    
    # Ordering
    participants = participants.order_by('-registered_at')
    
    clubs = Club.objects.all()
    activities = Activity.objects.all()
    
    context = {
        'participants': participants,
        'clubs': clubs,
        'activities': activities,
        'selected_activity': activity_id,
        'selected_club': club_id,
        'search': search,
    }
    
    return render(request, 'admin/participants.html', context)


@login_required
@admin_required
def admin_announcements(request):
    """View all announcements (read-only)"""
    announcements = Announcement.objects.all().select_related('club', 'created_by')
    
    # Filter by club
    club_id = request.GET.get('club')
    if club_id:
        announcements = announcements.filter(Q(club_id=club_id) | Q(club__isnull=True))
    elif club_id == '':
        announcements = announcements.filter(club__isnull=True)
    
    # Filter by status
    status = request.GET.get('status', 'all')
    if status == 'active':
        announcements = announcements.filter(is_active=True)
    elif status == 'inactive':
        announcements = announcements.filter(is_active=False)
    
    # Ordering
    announcements = announcements.order_by('-created_at')
    
    clubs = Club.objects.all()
    
    context = {
        'announcements': announcements,
        'clubs': clubs,
        'selected_club': club_id,
        'status': status,
    }
    
    return render(request, 'admin/announcements.html', context)


@login_required
@admin_required
def admin_notifications(request):
    """View system notifications (read-only)"""
    notifications = Notification.objects.all().select_related('user')
    
    # Filter by type
    notif_type = request.GET.get('type', 'all')
    if notif_type != 'all':
        notifications = notifications.filter(type=notif_type)
    
    # Filter by read status
    read_status = request.GET.get('read', 'all')
    if read_status == 'read':
        notifications = notifications.filter(read=True)
    elif read_status == 'unread':
        notifications = notifications.filter(read=False)
    
    # Search
    search = request.GET.get('search', '')
    if search:
        notifications = notifications.filter(Q(title__icontains=search) | Q(message__icontains=search))
    
    # Ordering
    notifications = notifications.order_by('-created_at')
    
    notification_types = [choice[0] for choice in Notification.NOTIFICATION_TYPES]
    
    context = {
        'notifications': notifications,
        'notification_types': notification_types,
        'selected_type': notif_type,
        'read_status': read_status,
        'search': search,
    }
    
    return render(request, 'admin/notifications.html', context)


@login_required
@admin_required
def admin_feedback(request):
    """View user feedback (read-only)"""
    feedback = Feedback.objects.all().select_related('user')
    
    # Filter by type
    feedback_type = request.GET.get('type', 'all')
    if feedback_type != 'all':
        feedback = feedback.filter(type=feedback_type)
    
    # Filter by status
    status = request.GET.get('status', 'all')
    if status != 'all':
        feedback = feedback.filter(status=status)
    
    # Search
    search = request.GET.get('search', '')
    if search:
        feedback = feedback.filter(Q(title__icontains=search) | Q(content__icontains=search))
    
    # Ordering
    feedback = feedback.order_by('-created_at')
    
    feedback_types = [choice[0] for choice in Feedback.FEEDBACK_TYPES]
    feedback_statuses = [choice[0] for choice in Feedback.FEEDBACK_STATUS]
    
    context = {
        'feedback': feedback,
        'feedback_types': feedback_types,
        'feedback_statuses': feedback_statuses,
        'selected_type': feedback_type,
        'selected_status': status,
        'search': search,
    }
    
    return render(request, 'admin/feedback.html', context)


@login_required
@admin_required
def admin_reports(request):
    """Generate analytics and reports"""
    
    # User Statistics
    user_stats = {
        'total': User.objects.count(),
        'leaders': User.objects.filter(role='leader').count(),
        'members': User.objects.filter(role='member').count(),
        'admins': User.objects.filter(role='admin').count(),
    }
    
    # Club Statistics
    clubs_data = Club.objects.annotate(
        member_count=Count('memberships', filter=Q(memberships__status='approved')),
        activity_count=Count('activities')
    ).order_by('-member_count')
    
    # Activity Statistics
    activities_data = Activity.objects.annotate(
        participant_count=Count('participants')
    ).order_by('-participant_count')
    
    # Membership Statistics
    membership_stats = ClubMembership.objects.values('status').annotate(count=Count('id'))
    
    # Activity Participation Statistics
    top_activities = Activity.objects.annotate(
        participant_count=Count('participants')
    ).order_by('-participant_count')[:10]
    
    top_clubs = Club.objects.annotate(
        member_count=Count('memberships', filter=Q(memberships__status='approved'))
    ).order_by('-member_count')[:10]
    
    # Time-based statistics
    last_7_days = timezone.now() - timedelta(days=7)
    new_users_7days = User.objects.filter(date_joined__gte=last_7_days).count()
    new_activities_7days = Activity.objects.filter(created_at__gte=last_7_days).count()
    
    # Feedback statistics
    feedback_by_type = Feedback.objects.values('type').annotate(count=Count('id'))
    feedback_by_status = Feedback.objects.values('status').annotate(count=Count('id'))
    
    context = {
        'user_stats': user_stats,
        'clubs_data': clubs_data,
        'activities_data': activities_data,
        'membership_stats': membership_stats,
        'top_activities': top_activities,
        'top_clubs': top_clubs,
        'new_users_7days': new_users_7days,
        'new_activities_7days': new_activities_7days,
        'feedback_by_type': feedback_by_type,
        'feedback_by_status': feedback_by_status,
    }
    
    return render(request, 'admin/reports.html', context)


@login_required
@admin_required
def admin_users(request):
    """View and manage all registered users"""
    
    # Get all users except superusers
    users = User.objects.all().order_by('-date_joined')
    
    # Filter by role
    role_filter = request.GET.get('role', '')
    if role_filter:
        users = users.filter(role=role_filter)
    
    # Search by username or email
    search = request.GET.get('search', '')
    if search:
        users = users.filter(Q(username__icontains=search) | Q(email__icontains=search) | Q(first_name__icontains=search) | Q(last_name__icontains=search))
    
    # Handle user deletion
    if request.method == 'POST':
        user_id = request.POST.get('delete_user_id')
        if user_id:
            try:
                user_to_delete = User.objects.get(id=user_id)
                # Don't allow deleting superusers or self
                if user_to_delete.is_superuser:
                    messages.error(request, 'Cannot delete superuser accounts.')
                elif user_to_delete.id == request.user.id:
                    messages.error(request, 'You cannot delete your own account.')
                else:
                    username = user_to_delete.username
                    user_to_delete.delete()
                    messages.success(request, f'User "{username}" has been deleted successfully.')
                    return redirect('admin_view_users')
            except User.DoesNotExist:
                messages.error(request, 'User not found.')
    
    # Statistics
    total_users = User.objects.count()
    total_admins = User.objects.filter(role='admin').count()
    total_leaders = User.objects.filter(role='leader').count()
    total_members = User.objects.filter(role='member').count()
    pending_leaders = LeaderApplication.objects.filter(status='pending').count()
    
    context = {
        'users': users,
        'search': search,
        'role_filter': role_filter,
        'total_users': total_users,
        'total_admins': total_admins,
        'total_leaders': total_leaders,
        'total_members': total_members,
        'pending_leaders': pending_leaders,
    }
    
    return render(request, 'admin/users.html', context)
