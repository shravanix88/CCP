from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponseForbidden
from django.contrib.auth import get_user_model
from .models import Club, ClubMembership, Activity, ActivityParticipant, Announcement, Feedback, Report, Notification
from .forms import ClubForm, ActivityForm, AnnouncementForm, NotificationForm, LeaderNotificationForm
from django import forms

User = get_user_model()


def home_view(request):
    clubs = Club.objects.filter(is_active=True)[:6]
    upcoming_activities = Activity.objects.filter(is_active=True, date__gte=timezone.now().date())[:6]
    
    context = {
        'clubs': clubs,
        'upcoming_activities': upcoming_activities,
    }
    return render(request, 'clubs/home.html', context)


def club_list_view(request):
    clubs = Club.objects.filter(is_active=True)
    return render(request, 'clubs/club_list.html', {'clubs': clubs})


@login_required
def member_dashboard_view(request):
    """Member/User dashboard showing their clubs, activities, and notifications"""
    from .forms import SuggestionForm
    from .models import Suggestion

    # Only allow suggestions for clubs where user is an approved member
    member_clubs = Club.objects.filter(
        memberships__user=request.user,
        memberships__status='approved'
    ).distinct()

    # Handle suggestion form submission
    suggestion_form = None
    suggestion_success = False
    if request.method == 'POST' and 'submit_suggestion' in request.POST:
        suggestion_form = SuggestionForm(request.POST)
        club_id = request.POST.get('club_id')
        club = Club.objects.filter(id=club_id, memberships__user=request.user, memberships__status='approved').first()
        if not club:
            return HttpResponseForbidden("You are not a member of this club.")
        if suggestion_form.is_valid():
            Suggestion.objects.create(
                member=request.user,
                club=club,
                content=suggestion_form.cleaned_data['content']
            )
            suggestion_success = True
            suggestion_form = SuggestionForm()  # reset form
        else:
            suggestion_success = False
    else:
        suggestion_form = SuggestionForm()

    # Get suggestions submitted by this user
    my_suggestions = Suggestion.objects.filter(member=request.user).select_related('club').order_by('-created_at')

    # Get activities the user is registered for
    registered_activities = Activity.objects.filter(
        participants__user=request.user,
        is_active=True
    ).select_related('club').order_by('-date')[:10]

    # Get all clubs the user can see
    all_clubs = Club.objects.filter(is_active=True)

    # Get notifications sent to this user by club leaders
    member_notifications = Notification.objects.filter(
        user=request.user
    ).select_related('user').order_by('-created_at')[:10]

    # Get unread notification count (separate query before slicing)
    unread_notifications = Notification.objects.filter(user=request.user, read=False).count()

    context = {
        'member_clubs': member_clubs,
        'registered_activities': registered_activities,
        'all_clubs': all_clubs,
        'member_notifications': member_notifications,
        'unread_notifications': unread_notifications,
        'now': timezone.now(),
        'suggestion_form': suggestion_form,
        'suggestion_success': suggestion_success,
        'my_suggestions': my_suggestions,
    }
    return render(request, 'clubs/member_dashboard.html', context)


def club_detail_view(request, pk):
    club = get_object_or_404(Club, pk=pk)
    activities = club.activities.filter(is_active=True).order_by('-date')[:5]
    members = club.memberships.filter(status='approved').select_related('user')
    
    is_member = False
    membership_status = None
    if request.user.is_authenticated:
        membership = ClubMembership.objects.filter(user=request.user, club=club).first()
        if membership:
            is_member = membership.status == 'approved'
            membership_status = membership.status
    
    context = {
        'club': club,
        'activities': activities,
        'members': members,
        'is_member': is_member,
        'membership_status': membership_status,
    }
    return render(request, 'clubs/club_detail.html', context)


@login_required
def join_club_view(request, pk):
    club = get_object_or_404(Club, pk=pk)
    
    existing = ClubMembership.objects.filter(user=request.user, club=club).first()
    if existing:
        if existing.status == 'approved':
            messages.info(request, 'You are already a member of this club.')
        elif existing.status == 'pending':
            messages.info(request, 'Your membership request is pending approval.')
        else:
            existing.status = 'pending'
            existing.save()
            messages.success(request, 'Your membership request has been resubmitted.')
    else:
        ClubMembership.objects.create(user=request.user, club=club)
        messages.success(request, 'Membership request submitted! Waiting for approval.')
    
    return redirect('club_detail', pk=pk)


@login_required
def leave_club_view(request, pk):
    club = get_object_or_404(Club, pk=pk)
    membership = ClubMembership.objects.filter(user=request.user, club=club).first()
    
    if membership:
        membership.delete()
        messages.success(request, f'You have left {club.name}.')
    
    return redirect('club_detail', pk=pk)


# Club Leader Views

@login_required
def leader_dashboard_view(request):
    from .models import Suggestion

    if not (request.user.is_club_leader() or request.user.is_admin()):
        return HttpResponseForbidden("You don't have permission to access this page.")
    
    led_clubs = Club.objects.filter(leader=request.user)
    pending_requests = ClubMembership.objects.filter(
        club__in=led_clubs, 
        status='pending'
    ).select_related('user', 'club')
    
    # Get all approved members for each club
    approved_members = ClubMembership.objects.filter(
        club__in=led_clubs,
        status='approved'
    ).select_related('user', 'club')
    
    # Get announcements for all led clubs
    announcements = Announcement.objects.filter(club__in=led_clubs).order_by('-created_at')[:5]
    
    # Get feedback for activities in led clubs
    led_activities = Activity.objects.filter(club__in=led_clubs)
    feedback = Feedback.objects.filter(activity__in=led_activities).order_by('-created_at')[:5]
    
    # Get reports for activities in led clubs
    reports = Report.objects.filter(activity__in=led_activities).order_by('-created_at')[:5]
    
    # Get all activities for the led clubs
    activities = Activity.objects.filter(club__in=led_clubs).order_by('-date')
    
    # Get announcements for all led clubs
    all_announcements = Announcement.objects.filter(club__in=led_clubs).order_by('-created_at')[:5]
    
    # RECEIVED NOTIFICATIONS - notifications about club activities (participation, feedback, membership, etc.)
    # These are notifications created by the system when users interact with the club
    received_notifications = Notification.objects.filter(
        user=request.user,
        created_by__isnull=True  # System-generated notifications (not sent by a user)
    ).order_by('-created_at')[:10]
    
    # Also include notifications where the leader is the recipient but created by the system
    # This includes: participation alerts, feedback alerts, membership requests, etc.
    received_notifications_count = Notification.objects.filter(
        user=request.user,
        created_by__isnull=True
    ).count()
    
    unread_received_count = Notification.objects.filter(
        user=request.user,
        created_by__isnull=True,
        read=False
    ).count()
    
    # SENT NOTIFICATIONS - notifications sent by the leader (exclude admin users from display)
    sent_notifications = Notification.objects.filter(
        created_by=request.user,
        club__in=led_clubs
    ).exclude(
        user__role='admin'
    ).select_related('user', 'club').order_by('-created_at')[:10]
    
    sent_notifications_count = Notification.objects.filter(
        created_by=request.user,
        club__in=led_clubs
    ).exclude(
        user__role='admin'
    ).count()
    
    # Count read/unread sent notifications (exclude admin users)
    sent_read_count = Notification.objects.filter(
        created_by=request.user,
        club__in=led_clubs,
        read=True
    ).exclude(
        user__role='admin'
    ).count()
    
    sent_unread_count = Notification.objects.filter(
        created_by=request.user,
        club__in=led_clubs,
        read=False
    ).exclude(
        user__role='admin'
    ).count()
    
    # Handle announcement form
    announcement_form = AnnouncementForm()
    if request.method == 'POST' and 'announcement_submit' in request.POST:
        announcement_form = AnnouncementForm(request.POST)
        if announcement_form.is_valid():
            # If only one club, create announcement for that club
            if led_clubs.count() == 1:
                announcement = announcement_form.save(commit=False)
                announcement.club = led_clubs.first()
                announcement.created_by = request.user
                announcement.save()
                messages.success(request, 'Announcement created successfully!')
                return redirect('leader_dashboard')
    
    # Handle notification form - send notifications to all users
    notification_form = LeaderNotificationForm()
    if request.method == 'POST' and 'notification_submit' in request.POST:
        notification_form = LeaderNotificationForm(request.POST)
        if notification_form.is_valid():
            title = notification_form.cleaned_data['title']
            message_text = notification_form.cleaned_data['message']
            
            notifications_created = 0
            default_club = led_clubs.first() if led_clubs.exists() else None
            
            # Send to all users except the sender
            all_users = User.objects.exclude(pk=request.user.pk)
            for user in all_users:
                Notification.objects.create(
                    user=user,
                    created_by=request.user,
                    club=default_club,
                    type='announcement',
                    title=title,
                    message=message_text
                )
                notifications_created += 1
            
            if notifications_created > 0:
                messages.success(request, f'Notification sent to {notifications_created} user(s)!')
            else:
                messages.info(request, 'No other users to send notification to.')
            return redirect('leader_dashboard')
    
    # Handle suggestion accept/reject
    if request.method == 'POST' and 'suggestion_action' in request.POST:
        suggestion_id = request.POST.get('suggestion_id')
        action = request.POST.get('suggestion_action')
        response_text = request.POST.get('response', '').strip()
        suggestion = Suggestion.objects.filter(id=suggestion_id, club__in=led_clubs).first()
        if not suggestion or suggestion.status != 'pending':
            return HttpResponseForbidden("Invalid suggestion or already reviewed.")
        if action == 'accept':
            suggestion.status = 'accepted'
            suggestion.response = response_text
            suggestion.reviewed_at = timezone.now()
            suggestion.save()
        elif action == 'reject':
            suggestion.status = 'rejected'
            suggestion.response = response_text
            suggestion.reviewed_at = timezone.now()
            suggestion.save()
        messages.success(request, f'Suggestion {action}ed.')
        return redirect('leader_dashboard')

    # List all suggestions for clubs led by this leader
    club_suggestions = Suggestion.objects.filter(club__in=led_clubs).select_related('member', 'club').order_by('-created_at')

    context = {
        'led_clubs': led_clubs,
        'pending_requests': pending_requests,
        'approved_members': approved_members,
        'announcements': announcements,
        'all_announcements': all_announcements,
        'feedback': feedback,
        'reports': reports,
        'activities': activities,
        'received_notifications': received_notifications,
        'received_notifications_count': received_notifications_count,
        'unread_received_count': unread_received_count,
        'sent_notifications': sent_notifications,
        'sent_notifications_count': sent_notifications_count,
        'sent_read_count': sent_read_count,
        'sent_unread_count': sent_unread_count,
        'announcement_form': announcement_form,
        'notification_form': notification_form,
        'club_suggestions': club_suggestions,
    }
    return render(request, 'clubs/leader_dashboard.html', context)


@login_required
def approve_membership_view(request, pk):
    membership = get_object_or_404(ClubMembership, pk=pk)
    
    if request.user != membership.club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to approve this request.")
    
    membership.status = 'approved'
    membership.approved_at = timezone.now()
    membership.save()
    messages.success(request, f'{membership.user.username} has been approved.')
    
    return redirect('leader_dashboard')


@login_required
def reject_membership_view(request, pk):
    membership = get_object_or_404(ClubMembership, pk=pk)
    
    if request.user != membership.club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to reject this request.")
    
    membership.status = 'rejected'
    membership.save()
    messages.success(request, f'{membership.user.username} has been rejected.')
    
    return redirect('leader_dashboard')


@login_required
def remove_member_view(request, pk):
    """Remove a member from a club"""
    membership = get_object_or_404(ClubMembership, pk=pk)
    
    if request.user != membership.club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to remove this member.")
    
    club_name = membership.club.name
    member_username = membership.user.username
    membership.delete()
    messages.success(request, f'{member_username} has been removed from {club_name}.')
    
    return redirect('leader_dashboard')


# Activity Views
def activity_list_view(request):
    activities = Activity.objects.filter(is_active=True, date__gte=timezone.now().date())
    return render(request, 'clubs/activity_list.html', {'activities': activities})


def activity_detail_view(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    participants = activity.participants.select_related('user')
    
    is_participant = False
    if request.user.is_authenticated:
        is_participant = activity.participants.filter(user=request.user).exists()
    
    # Get activity-specific feedback and reports
    activity_feedback = Feedback.objects.filter(activity=activity).select_related('user').order_by('-created_at')
    activity_reports = Report.objects.filter(activity=activity).select_related('user').order_by('-created_at')
    
    # Get club announcements
    club_announcements = Announcement.objects.filter(club=activity.club).select_related('created_by').order_by('-created_at')[:5]
    
    # Check if user is club leader for this activity (admin should NOT have leader privileges)
    is_club_leader = False
    if request.user.is_authenticated:
        is_club_leader = activity.club.leader == request.user
    
    context = {
        'activity': activity,
        'participants': participants,
        'is_participant': is_participant,
        'can_join': activity.can_join(request.user) if request.user.is_authenticated else False,
        'now': timezone.now(),
        'activity_feedback': activity_feedback,
        'activity_reports': activity_reports,
        'club_announcements': club_announcements,
        'is_club_leader': is_club_leader,
    }
    return render(request, 'clubs/activity_detail.html', context)


@login_required
def join_activity_view(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    
    if not activity.can_join(request.user):
        messages.error(request, 'You cannot join this activity.')
        return redirect('activity_detail', pk=pk)
    
    ActivityParticipant.objects.create(activity=activity, user=request.user)
    messages.success(request, f'You have registered for {activity.title}!')
    
    return redirect('activity_detail', pk=pk)


@login_required
def leave_activity_view(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    participant = ActivityParticipant.objects.filter(activity=activity, user=request.user).first()
    
    if participant:
        participant.delete()
        messages.success(request, f'You have left {activity.title}.')
    
    return redirect('activity_detail', pk=pk)


@login_required
def create_activity_view(request, club_pk):
    club = get_object_or_404(Club, pk=club_pk)
    
    if request.user != club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to create activities for this club.")
    
    if request.method == 'POST':
        form = ActivityForm(request.POST, request.FILES)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.club = club
            activity.created_by = request.user
            activity.save()
            messages.success(request, 'Activity created successfully!')
            return redirect('activity_detail', pk=activity.pk)
    else:
        form = ActivityForm()
    
    return render(request, 'clubs/create_activity.html', {'form': form, 'club': club})


@login_required
def edit_activity_view(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    
    if request.user != activity.club.leader:
        return HttpResponseForbidden("Only the club leader can edit this activity.")
    
    if request.method == 'POST':
        form = ActivityForm(request.POST, request.FILES, instance=activity)
        if form.is_valid():
            form.save()
            messages.success(request, 'Activity updated successfully!')
            return redirect('activity_detail', pk=activity.pk)
    else:
        form = ActivityForm(instance=activity)
    
    return render(request, 'clubs/edit_activity.html', {'form': form, 'activity': activity})


@login_required
def delete_activity_view(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    
    if request.user != activity.club.leader:
        return HttpResponseForbidden("Only the club leader can delete this activity.")
    
    club_pk = activity.club.pk
    activity.delete()
    messages.success(request, 'Activity deleted successfully!')
    
    return redirect('club_detail', pk=club_pk)


# Admin Club Management Views
@login_required
def create_club_view(request):
    if not request.user.is_admin():
        return HttpResponseForbidden("Only admins can create clubs.")
    
    from .forms import ClubForm
    from accounts.models import User
    
    if request.method == 'POST':
        form = ClubForm(request.POST, request.FILES)
        leader_id = request.POST.get('leader')
        if form.is_valid():
            club = form.save(commit=False)
            if leader_id:
                leader = User.objects.filter(pk=leader_id).first()
                if leader:
                    club.leader = leader
                    # Update the user's role to leader
                    leader.role = 'leader'
                    leader.save()
            club.save()
            messages.success(request, f'Club "{club.name}" created successfully!')
            return redirect('club_detail', pk=club.pk)
    else:
        form = ClubForm()
    
    # Get all users who can be leaders
    potential_leaders = User.objects.filter(is_active=True).exclude(role='admin')
    
    return render(request, 'clubs/create_club.html', {
        'form': form,
        'potential_leaders': potential_leaders,
    })


@login_required
def edit_club_view(request, pk):
    club = get_object_or_404(Club, pk=pk)
    # Allow only admin or the club leader to edit
    if not (request.user.is_admin() or request.user == club.leader):
        return HttpResponseForbidden("Only the club leader or admin can edit this club.")
    
    from .forms import ClubForm
    from accounts.models import User
    
    if request.method == 'POST':
        form = ClubForm(request.POST, request.FILES, instance=club)
        # Only admins can change leader, leaders can only edit their own club info
        if form.is_valid():
            club = form.save(commit=False)
            if request.user.is_admin():
                leader_id = request.POST.get('leader')
                old_leader = club.leader
                new_leader = None
                if leader_id:
                    new_leader = User.objects.filter(pk=leader_id).first()
                # Update old leader's role if they're no longer leading any club
                if old_leader and old_leader != new_leader:
                    other_clubs = Club.objects.filter(leader=old_leader).exclude(pk=club.pk)
                    if not other_clubs.exists():
                        old_leader.role = 'member'
                        old_leader.save()
                # Set new leader
                if new_leader:
                    club.leader = new_leader
                    new_leader.role = 'leader'
                    new_leader.save()
                else:
                    club.leader = None
            club.save()
            messages.success(request, f'Club "{club.name}" updated successfully!')
            return redirect('club_detail', pk=club.pk)
    else:
        form = ClubForm(instance=club)
    # Only admins can see potential_leaders for leader change
    context = {'form': form, 'club': club}
    if request.user.is_admin():
        potential_leaders = User.objects.filter(is_active=True).exclude(role='admin')
        context['potential_leaders'] = potential_leaders
    return render(request, 'clubs/edit_club.html', context)


@login_required
def delete_club_view(request, pk):
    if not request.user.is_admin():
        return HttpResponseForbidden("Only admins can delete clubs.")
    
    club = get_object_or_404(Club, pk=pk)
    club_name = club.name
    
    # Update leader's role if they're no longer leading any club
    if club.leader:
        other_clubs = Club.objects.filter(leader=club.leader).exclude(pk=club.pk)
        if not other_clubs.exists():
            club.leader.role = 'member'
            club.leader.save()
    
    club.delete()
    messages.success(request, f'Club "{club_name}" deleted successfully!')
    
    return redirect('club_list')


@login_required
def admin_dashboard_view(request):
    if not request.user.is_admin():
        return HttpResponseForbidden("Only admins can access this page.")
    
    from accounts.models import User
    
    clubs = Club.objects.all().select_related('leader')
    leaders = User.objects.filter(role='leader')
    members = User.objects.filter(role='member')
    pending_memberships = ClubMembership.objects.filter(status='pending').select_related('user', 'club')
    
    return render(request, 'clubs/admin_dashboard.html', {
        'clubs': clubs,
        'leaders': leaders,
        'members': members,
        'pending_memberships': pending_memberships,
    })


@login_required
def manage_leaders_view(request):
    if not request.user.is_admin():
        return HttpResponseForbidden("Only admins can manage leaders.")
    
    from accounts.models import User
    
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        action = request.POST.get('action')
        
        user = User.objects.filter(pk=user_id).first()
        if user:
            if action == 'make_leader':
                user.role = 'leader'
                user.save()
                messages.success(request, f'{user.username} is now a Club Leader.')
            elif action == 'remove_leader':
                # Check if they're leading any clubs
                led_clubs = Club.objects.filter(leader=user)
                if led_clubs.exists():
                    messages.error(request, f'{user.username} is still leading clubs. Remove them from clubs first.')
                else:
                    user.role = 'member'
                    user.save()
                    messages.success(request, f'{user.username} is now a regular member.')
        
        return redirect('manage_leaders')
    
    leaders = User.objects.filter(role='leader')
    potential_leaders = User.objects.filter(role='member', is_active=True)
    
    return render(request, 'clubs/manage_leaders.html', {
        'leaders': leaders,
        'potential_leaders': potential_leaders,
    })

@login_required
def club_profile_view(request, pk):
    """Club profile page for club leaders showing all club details"""
    club = get_object_or_404(Club, pk=pk)
    
    # Only club leader or admin can view this page
    if request.user != club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to view this club profile.")
    
    # Get club members
    members = club.memberships.filter(status='approved').select_related('user')
    
    # Get club activities
    activities = club.activities.filter(is_active=True).order_by('-date')
    
    # Get pending membership requests
    pending_requests = club.memberships.filter(status='pending').select_related('user')
    
    # Get club statistics
    total_members = members.count()
    total_activities = club.activities.filter(is_active=True).count()
    total_participants = ActivityParticipant.objects.filter(
        activity__club=club,
        status='approved'
    ).count()
    
    context = {
        'club': club,
        'members': members,
        'activities': activities,
        'pending_requests': pending_requests,
        'total_members': total_members,
        'total_activities': total_activities,
        'total_participants': total_participants,
    }
    return render(request, 'clubs/club_profile.html', context)


# Announcement Forms and Views
class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
                'placeholder': 'Announcement title'
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
                'rows': 6,
                'placeholder': 'Write your announcement here...'
            }),
        }


@login_required
def create_announcement_view(request, club_pk):
    """Create an announcement for a club"""
    club = get_object_or_404(Club, pk=club_pk)
    
    # Check if user is the club leader
    if club.leader != request.user:
        messages.error(request, 'Only the club leader can create announcements.')
        return redirect('club_detail', pk=club.pk)
    
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.club = club
            announcement.created_by = request.user
            announcement.save()
            messages.success(request, 'Announcement created successfully!')
            return redirect('club_profile', pk=club.pk)
    else:
        form = AnnouncementForm()
    
    return render(request, 'clubs/create_announcement.html', {
        'form': form,
        'club': club,
    })


# Activity Report Forms and Views
class ActivityReportForm(forms.ModelForm):
    title = forms.CharField(
        max_length=200,
        min_length=3,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Report title (3-200 characters)'
        })
    )
    place = forms.CharField(
        max_length=200,
        min_length=2,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Location/Place'
        })
    )
    description = forms.CharField(
        min_length=20,
        max_length=10000,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'rows': 12,
            'placeholder': 'Detailed description of the report (minimum 20 characters)...'
        })
    )
    
    class Meta:
        model = Report
        fields = ['title', 'place', 'date', 'time', 'end_time', 'description']
        widgets = {
            'date': forms.DateInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
                'type': 'date'
            }),
            'time': forms.TimeInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
                'type': 'time'
            }),
            'end_time': forms.TimeInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
                'type': 'time'
            }),
        }
    
    def clean_title(self):
        """Validate report title"""
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 3:
            raise forms.ValidationError('Title must be at least 3 characters long')
        return title
    
    def clean_description(self):
        """Validate report description"""
        description = self.cleaned_data.get('description', '').strip()
        if len(description) < 20:
            raise forms.ValidationError('Description must be at least 20 characters long')
        return description
    
    def clean(self):
        """Cross-field validation"""
        cleaned_data = super().clean()
        time = cleaned_data.get('time')
        end_time = cleaned_data.get('end_time')
        
        # Validate that end time is after start time
        if time and end_time and end_time <= time:
            self.add_error('end_time', 'End time must be after start time')
        
        return cleaned_data


@login_required
def create_activity_report_view(request, activity_pk):
    """Create a report/feedback for an activity"""
    activity = get_object_or_404(Activity, pk=activity_pk)
    club = activity.club
    
    # Check if user is the club leader
    if club.leader != request.user:
        messages.error(request, 'Only the club leader can create activity reports.')
        return redirect('activity_detail', pk=activity.pk)
    
    # Check if a report already exists for this activity
    existing_report = Report.objects.filter(activity=activity).first()
    if existing_report:
        messages.warning(request, 'A report already exists for this activity. Please edit or delete the existing report first.')
        return redirect('activity_detail', pk=activity.pk)
    
    if request.method == 'POST':
        form = ActivityReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.activity = activity
            report.user = request.user
            report.save()
            messages.success(request, 'Activity report created successfully!')
            return redirect('activity_detail', pk=activity.pk)
    else:
        form = ActivityReportForm()
    
    return render(request, 'clubs/create_activity_report.html', {
        'form': form,
        'activity': activity,
        'club': club,
    })


@login_required
def edit_activity_report_view(request, pk):
    """Edit an activity report"""
    report = get_object_or_404(Report, pk=pk)
    activity = report.activity
    club = activity.club if activity else None
    
    # Check if user is the club leader
    if (not club or club.leader != request.user):
        messages.error(request, 'Only the club leader can edit this report.')
        return redirect('activity_detail', pk=activity.pk) if activity else redirect('home')
    
    if request.method == 'POST':
        form = ActivityReportForm(request.POST, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, 'Activity report updated successfully!')
            return redirect('activity_detail', pk=activity.pk)
    else:
        form = ActivityReportForm(instance=report)
    
    return render(request, 'clubs/edit_activity_report.html', {
        'form': form,
        'report': report,
        'activity': activity,
        'club': club,
    })


@login_required
def delete_activity_report_view(request, pk):
    """Delete an activity report"""
    report = get_object_or_404(Report, pk=pk)
    activity = report.activity
    club = activity.club if activity else None
    
    # Check if user is the club leader
    if (not club or club.leader != request.user):
        messages.error(request, 'Only the club leader can delete this report.')
        return redirect('activity_detail', pk=activity.pk) if activity else redirect('home')
    
    if request.method == 'POST':
        report.delete()
        messages.success(request, 'Activity report deleted successfully!')
        return redirect('activity_detail', pk=activity.pk)
    
    return render(request, 'clubs/delete_activity_report.html', {
        'report': report,
        'activity': activity,
        'club': club,
    })


# Club Leader Dashboard Modules: Announcements, Feedback, Reports, Notifications

@login_required
def leader_announcements_view(request, club_pk):
    """View and manage announcements for a club"""
    club = get_object_or_404(Club, pk=club_pk)
    
    if request.user != club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to access this.")
    
    announcements = Announcement.objects.filter(club=club).order_by('-created_at')
    
    context = {
        'club': club,
        'announcements': announcements,
    }
    return render(request, 'clubs/leader_announcements.html', context)


@login_required
def all_leader_announcements_view(request):
    """View all announcements created by the leader across all their clubs"""
    led_clubs = Club.objects.filter(leader=request.user)
    announcements = Announcement.objects.filter(club__in=led_clubs).order_by('-created_at')
    
    context = {
        'announcements': announcements,
    }
    return render(request, 'clubs/all_leader_announcements.html', context)


@login_required
def create_leader_announcement_view(request, club_pk):
    """Create an announcement for a club"""
    club = get_object_or_404(Club, pk=club_pk)
    
    if request.user != club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to create announcements for this club.")
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        
        if title and content:
            announcement = Announcement.objects.create(
                title=title,
                content=content,
                club=club,
                created_by=request.user
            )
            messages.success(request, 'Announcement created successfully!')
            return redirect('leader_announcements', club_pk=club.pk)
        else:
            messages.error(request, 'Please fill in all fields.')
    
    context = {'club': club}
    return render(request, 'clubs/create_leader_announcement.html', context)


@login_required
def edit_leader_announcement_view(request, pk):
    """Edit a club announcement"""
    announcement = get_object_or_404(Announcement, pk=pk)
    club = announcement.club
    
    if request.user != club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to edit this announcement.")
    
    if request.method == 'POST':
        announcement.title = request.POST.get('title', announcement.title)
        announcement.content = request.POST.get('content', announcement.content)
        announcement.save()
        messages.success(request, 'Announcement updated successfully!')
        return redirect('leader_announcements', club_pk=club.pk)
    
    context = {
        'announcement': announcement,
        'club': club,
    }
    return render(request, 'clubs/edit_leader_announcement.html', context)


@login_required
def delete_leader_announcement_view(request, pk):
    """Delete a club announcement"""
    announcement = get_object_or_404(Announcement, pk=pk)
    club = announcement.club
    
    if request.user != club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to delete this announcement.")
    
    announcement.delete()
    messages.success(request, 'Announcement deleted successfully!')
    return redirect('leader_announcements', club_pk=club.pk)


@login_required
def leader_feedback_view(request, activity_pk):
    """View feedback for an activity"""
    activity = get_object_or_404(Activity, pk=activity_pk)
    club = activity.club
    
    if request.user != club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to access this.")
    
    feedback = Feedback.objects.filter(activity=activity).order_by('-created_at')
    
    # Get status filter from request
    status_filter = request.GET.get('status')
    if status_filter:
        feedback = feedback.filter(status=status_filter)
    
    context = {
        'activity': activity,
        'club': club,
        'feedback': feedback,
        'status_choices': Feedback.FEEDBACK_STATUS,
        'current_status': status_filter,
    }
    return render(request, 'clubs/leader_feedback.html', context)


@login_required
def leader_reports_view(request, activity_pk):
    """View reports for an activity"""
    activity = get_object_or_404(Activity, pk=activity_pk)
    club = activity.club
    
    if request.user != club.leader and not request.user.is_admin():
        return HttpResponseForbidden("You don't have permission to access this.")
    
    reports = Report.objects.filter(activity=activity).order_by('-created_at')
    
    # Get status filter from request
    status_filter = request.GET.get('status')
    if status_filter:
        reports = reports.filter(status=status_filter)
    
    context = {
        'activity': activity,
        'club': club,
        'reports': reports,
        'status_choices': Report.REPORT_STATUS,
        'current_status': status_filter,
    }
    return render(request, 'clubs/leader_reports.html', context)


@login_required
def leader_notifications_view(request):
    """View all notifications - both received and sent by the leader"""
    led_clubs = Club.objects.filter(leader=request.user)
    
    # Get received notifications (system-generated for the leader)
    received_notifications = Notification.objects.filter(
        user=request.user,
        created_by__isnull=True
    ).order_by('-created_at')
    
    # Get sent notifications (sent by leader - exclude admin users from display)
    sent_notifications = Notification.objects.filter(
        created_by=request.user,
        club__in=led_clubs
    ).exclude(
        user__role='admin'
    ).select_related('user', 'club').order_by('-created_at')
    
    context = {
        'received_notifications': received_notifications,
        'sent_notifications': sent_notifications,
    }
    return render(request, 'clubs/leader_notifications.html', context)


@login_required
def edit_notification_view(request, pk):
    """Edit a notification sent by the leader"""
    notification = get_object_or_404(Notification, pk=pk)
    
    # Only the creator of the notification can edit it
    if notification.created_by != request.user:
        return HttpResponseForbidden("You don't have permission to edit this notification.")
    
    if request.method == 'POST':
        notification_form = NotificationForm(request.POST, instance=notification)
        if notification_form.is_valid():
            notification_form.save()
            messages.success(request, 'Notification updated successfully!')
            return redirect('leader_notifications')
    else:
        notification_form = NotificationForm(instance=notification)
    
    context = {
        'notification': notification,
        'notification_form': notification_form,
    }
    return render(request, 'clubs/edit_notification.html', context)


@login_required
def delete_notification_view(request, pk):
    """Delete a notification sent by the leader"""
    notification = get_object_or_404(Notification, pk=pk)
    
    # Only the creator of the notification can delete it
    if notification.created_by != request.user:
        return HttpResponseForbidden("You don't have permission to delete this notification.")
    
    if request.method == 'POST':
        notification.delete()
        messages.success(request, 'Notification deleted successfully!')
        return redirect('leader_notifications')
    
    context = {
        'notification': notification,
    }
    return render(request, 'clubs/delete_notification.html', context)


@login_required
def toggle_notification_read_view(request, pk):
    """Toggle notification read/unread status - for members to mark notifications from leaders"""
    notification = get_object_or_404(Notification, pk=pk)
    
    # Only the notification recipient can toggle read status
    if notification.user != request.user:
        return HttpResponseForbidden("You don't have permission to modify this notification.")
    
    # Toggle read status and set timestamp
    if notification.read:
        notification.read = False
        notification.read_at = None
    else:
        notification.read = True
        notification.read_at = timezone.now()
    notification.save()
    
    status = "read" if notification.read else "unread"
    messages.success(request, f'Notification marked as {status}.')
    
    # Redirect back to member dashboard
    return redirect('member_dashboard')


@login_required
def submit_activity_feedback_view(request, activity_pk):
    """Submit feedback for an activity"""
    activity = get_object_or_404(Activity, pk=activity_pk)
    
    # Admins and club leaders should not submit feedback
    if request.user.is_admin() or request.user.is_superuser or request.user == activity.club.leader:
        messages.error(request, 'Admins and club leaders cannot submit feedback.')
        return redirect('activity_detail', pk=activity.pk)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        feedback_type = request.POST.get('type', 'praise')
        
        if title and content:
            feedback = Feedback.objects.create(
                user=request.user,
                activity=activity,
                title=title,
                content=content,
                type=feedback_type,
                status='new'
            )
            
            # Create notification for club leader
            if activity.club.leader:
                Notification.objects.create(
                    user=activity.club.leader,
                    type='feedback',
                    title=f'New Feedback: {activity.title}',
                    message=f'{request.user.get_full_name() or request.user.username} submitted feedback for {activity.title}.',
                    related_object_id=feedback.pk
                )
            
            messages.success(request, 'Thank you for your feedback!')
            return redirect('activity_detail', pk=activity.pk)
        else:
            messages.error(request, 'Please fill in all fields.')
    
    context = {
        'activity': activity,
        'feedback_types': Feedback.FEEDBACK_TYPES,
    }
    return render(request, 'clubs/submit_activity_feedback.html', context)