from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, LeaderApplication


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'student_id']
    ordering = ['-date_joined']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'phone', 'student_id', 'bio', 'profile_picture'),
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'email', 'first_name', 'last_name'),
        }),
    )
    
    actions = ['make_leader', 'make_member']
    
    @admin.action(description='Make selected users Club Leaders')
    def make_leader(self, request, queryset):
        queryset.update(role='leader')
        self.message_user(request, f'{queryset.count()} users have been made Club Leaders.')
    
    @admin.action(description='Make selected users Regular Members')
    def make_member(self, request, queryset):
        queryset.update(role='member')
        self.message_user(request, f'{queryset.count()} users have been made Regular Members.')


@admin.register(LeaderApplication)
class LeaderApplicationAdmin(admin.ModelAdmin):
    list_display = ['user', 'status', 'applied_at', 'reviewed_by', 'reviewed_at']
    list_filter = ['status', 'applied_at', 'reviewed_at']
    search_fields = ['user__username', 'user__email', 'reason']
    readonly_fields = ['applied_at', 'reviewed_at', 'reviewed_by']
    ordering = ['-applied_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'reason'),
        }),
        ('Review Status', {
            'fields': ('status', 'admin_notes', 'reviewed_by', 'reviewed_at'),
        }),
    )
