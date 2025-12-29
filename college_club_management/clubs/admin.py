from django.contrib import admin
from .models import Club, ClubMembership, Activity, ActivityParticipant, Announcement, Notification, Feedback


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ['name', 'leader', 'member_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description', 'leader__username']
    raw_id_fields = ['leader']
    ordering = ['name']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('leader')


@admin.register(ClubMembership)
class ClubMembershipAdmin(admin.ModelAdmin):
    list_display = ['user', 'club', 'status', 'joined_at', 'approved_at']
    list_filter = ['status', 'club', 'joined_at']
    search_fields = ['user__username', 'club__name']
    raw_id_fields = ['user', 'club']
    ordering = ['-joined_at']
    
    actions = ['approve_memberships', 'reject_memberships']
    
    @admin.action(description='Approve selected memberships')
    def approve_memberships(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='approved', approved_at=timezone.now())
        self.message_user(request, f'{queryset.count()} memberships have been approved.')
    
    @admin.action(description='Reject selected memberships')
    def reject_memberships(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f'{queryset.count()} memberships have been rejected.')


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['title', 'club', 'date', 'location', 'participant_count', 'max_participants', 'is_active']
    list_filter = ['is_active', 'club', 'date']
    search_fields = ['title', 'description', 'club__name', 'location']
    raw_id_fields = ['club', 'created_by']
    ordering = ['-date']
    date_hierarchy = 'date'


@admin.register(ActivityParticipant)
class ActivityParticipantAdmin(admin.ModelAdmin):
    list_display = ['user', 'activity', 'registered_at']
    list_filter = ['activity__club', 'registered_at']
    search_fields = ['user__username', 'activity__title']
    raw_id_fields = ['user', 'activity']
    ordering = ['-registered_at']


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'club', 'created_by', 'is_active', 'created_at']
    list_filter = ['is_active', 'club', 'created_at']
    search_fields = ['title', 'content', 'club__name']
    raw_id_fields = ['club', 'created_by']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'type', 'read', 'created_at']
    list_filter = ['type', 'read', 'created_at']
    search_fields = ['title', 'message', 'user__username']
    raw_id_fields = ['user']
    ordering = ['-created_at']
    readonly_fields = ['created_at']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['title', 'type', 'status', 'user', 'created_at']
    list_filter = ['type', 'status', 'created_at']
    search_fields = ['title', 'content', 'user__username', 'email']
    raw_id_fields = ['user']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
    
    actions = ['mark_reviewed', 'mark_in_progress', 'mark_resolved', 'mark_closed']
    
    @admin.action(description='Mark selected as reviewed')
    def mark_reviewed(self, request, queryset):
        queryset.update(status='reviewed')
        self.message_user(request, f'{queryset.count()} feedback items marked as reviewed.')
    
    @admin.action(description='Mark selected as in progress')
    def mark_in_progress(self, request, queryset):
        queryset.update(status='in_progress')
        self.message_user(request, f'{queryset.count()} feedback items marked as in progress.')
    
    @admin.action(description='Mark selected as resolved')
    def mark_resolved(self, request, queryset):
        queryset.update(status='resolved')
        self.message_user(request, f'{queryset.count()} feedback items marked as resolved.')
    
    @admin.action(description='Mark selected as closed')
    def mark_closed(self, request, queryset):
        queryset.update(status='closed')
        self.message_user(request, f'{queryset.count()} feedback items marked as closed.')
