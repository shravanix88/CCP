from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.views import PasswordResetView, PasswordResetConfirmView
from django.urls import reverse_lazy
import re
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, ClubLeaderRegistrationForm, LeaderLoginForm
from .models import LeaderApplication, User
from clubs.models import ClubMembership, ActivityParticipant, Club


def register_view(request):
    """Registration view for regular club members"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created successfully.')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def club_leader_register_view(request):
    """Registration view for club leaders - separate flow"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = ClubLeaderRegistrationForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration submitted! An admin will review your club leader application soon.')
            return redirect('home')
    else:
        form = ClubLeaderRegistrationForm()
    
    return render(request, 'accounts/club_leader_register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            
            # Check if user is a club leader - they should use leader login instead
            if user.role == 'leader':
                messages.error(request, 'Club leaders must use the Club Leader Login page.')
                return redirect('leader_login')
            
            # Check if user is admin - they should use admin panel
            if user.is_admin():
                login(request, user)
                messages.success(request, f'Welcome Admin, {user.username}!')
                return redirect('admin_view_dashboard')
            
            # Regular member login
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
    else:
        form = UserLoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def profile_view(request):
    memberships = ClubMembership.objects.filter(user=request.user).select_related('club')
    participations = ActivityParticipant.objects.filter(user=request.user).select_related('activity', 'activity__club')
    
    context = {
        'memberships': memberships,
        'participations': participations,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'accounts/edit_profile.html', {'form': form})


def leader_login_view(request):
    """Login view for club leaders"""
    if request.user.is_authenticated:
        if request.user.is_club_leader():
            return redirect('leader_dashboard')
        return redirect('home')
    
    if request.method == 'POST':
        form = LeaderLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_club_leader():
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}! Access your leader dashboard.')
                return redirect('leader_dashboard')
            else:
                # Check if they have a pending application
                try:
                    app = user.leader_application
                    if app.status == 'pending':
                        messages.warning(request, 'Your leader application is pending admin review. Please check back later.')
                    elif app.status == 'rejected':
                        messages.error(request, f'Your leader application was rejected. Reason: {app.admin_notes}')
                    else:
                        messages.error(request, 'This login is only for approved club leaders.')
                except:
                    messages.error(request, 'This login is only for club leaders. Please use the regular login.')
    else:
        form = LeaderLoginForm()
    
    return render(request, 'accounts/leader_login.html', {'form': form})


@login_required
def leader_applications_view(request):
    """Admin view to manage leader applications"""
    if not request.user.is_admin():
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')
    
    # Get all leader applications grouped by status
    pending_apps = LeaderApplication.objects.filter(status='pending')
    approved_apps = LeaderApplication.objects.filter(status='approved')
    rejected_apps = LeaderApplication.objects.filter(status='rejected')
    
    context = {
        'pending_apps': pending_apps,
        'approved_apps': approved_apps,
        'rejected_apps': rejected_apps,
    }
    
    return render(request, 'accounts/leader_applications.html', context)


@login_required
def approve_leader_application(request, app_id):
    """Admin approves a leader application and creates the club"""
    if not request.user.is_admin():
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('home')
    
    application = get_object_or_404(LeaderApplication, id=app_id)
    
    if request.method == 'POST':
        # Approve the application
        application.status = 'approved'
        application.reviewed_at = timezone.now()
        application.reviewed_by = request.user
        application.save()
        
        # Update user role to leader
        user = application.user
        user.role = 'leader'
        user.save()
        
        # Parse the application reason to extract club info
        reason_text = application.reason
        club_name = "New Club"
        club_description = ""
        
        # Try to extract club name and description from the application
        if "Club Name:" in reason_text:
            # Parse the structured format from ClubLeaderRegistrationForm
            name_match = re.search(r'Club Name:\s*(.+?)(?:\n|Club Description:|$)', reason_text, re.DOTALL)
            desc_match = re.search(r'Club Description:\s*(.+?)(?:\n\n|Leadership Reason:|$)', reason_text, re.DOTALL)
            
            if name_match:
                club_name = name_match.group(1).strip()
            if desc_match:
                club_description = desc_match.group(1).strip()
        else:
            # Fallback: use reason as description
            club_description = reason_text
            club_name = f"{user.get_full_name() or user.username}'s Club"
        
        # Create the club with the leader
        club = Club.objects.create(
            name=club_name,
            description=club_description,
            leader=user,
            is_active=True
        )
        
        messages.success(request, f'{user.username} has been approved as a club leader and "{club_name}" has been created!')
        return redirect('leader_applications')
    
    return render(request, 'accounts/approve_leader_application.html', {'application': application})


@login_required
def reject_leader_application(request, app_id):
    """Admin rejects a leader application"""
    if not request.user.is_admin():
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('home')
    
    application = get_object_or_404(LeaderApplication, id=app_id)
    
    if request.method == 'POST':
        admin_notes = request.POST.get('admin_notes', '')
        
        # Reject the application
        application.status = 'rejected'
        application.reviewed_at = timezone.now()
        application.reviewed_by = request.user
        application.admin_notes = admin_notes
        application.save()
        
        messages.success(request, f'{application.user.username}\'s leader application has been rejected.')
        return redirect('leader_applications')
    
    return render(request, 'accounts/reject_leader_application.html', {'application': application})


class CustomPasswordResetView(PasswordResetView):
    """Custom password reset view"""
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    success_url = reverse_lazy('password_reset_done')
    
    def form_valid(self, form):
        messages.info(self.request, 'Check your email for password reset instructions.')
        return super().form_valid(form)


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """Custom password reset confirm view"""
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('login')
    
    def form_valid(self, form):
        messages.success(self.request, 'Your password has been reset successfully! You can now login.')
        return super().form_valid(form)


def password_reset_done_view(request):
    """Password reset email sent confirmation"""
    return render(request, 'accounts/password_reset_done.html')
    
    return render(request, 'accounts/reject_leader_application.html', {'application': application})
