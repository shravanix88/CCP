from django.db import models
from django.conf import settings
from django.utils import timezone


class Club(models.Model):
    """Club model representing a college club"""
    name = models.CharField(max_length=100)
    description = models.TextField()
    logo = models.ImageField(upload_to='club_logos/', blank=True, null=True)
    leader = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='led_clubs'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
    
    def member_count(self):
        return self.memberships.filter(status='approved').count()
    
    @property
    def activities_count(self):
        return self.activities.count()
    
    class Meta:
        ordering = ['name']


class ClubMembership(models.Model):
    """Membership model for tracking club members"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='club_memberships'
    )
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='memberships')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    joined_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ['user', 'club']
        ordering = ['-joined_at']

    def __str__(self):
        return f"{self.user.username} - {self.club.name} ({self.status})"


class Activity(models.Model):
    """Activity model for club events and activities"""
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='activities')
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)
    location = models.CharField(max_length=200)
    max_participants = models.PositiveIntegerField(default=0, help_text="0 means unlimited")
    image = models.ImageField(upload_to='activity_images/', blank=True, null=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='created_activities'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Activities"
        ordering = ['-date']

    def __str__(self):
        return f"{self.title} - {self.club.name}"
    
    def participant_count(self):
        return self.participants.count()
    
    def is_full(self):
        if self.max_participants == 0:
            return False
        return self.participant_count() >= self.max_participants
    
    def can_join(self, user):
        if user is None or not user.is_authenticated:
            return False
        if not self.is_active:
            return False
        if self.is_full():
            return False
        if self.participants.filter(user=user).exists():
            return False
        return True


class ActivityParticipant(models.Model):
    """Model for tracking activity participants"""
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='participants')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='activity_participations'
    )
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['activity', 'user']


# Suggestion/Idea model for club members to send ideas to club leaders
class Suggestion(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='suggestions_sent'
    )
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='suggestions')
    content = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    response = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.member.username} to {self.club.name}: {self.content[:30]}... ({self.status})"
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.user.username} - {self.activity.title}"


class Announcement(models.Model):
    """Admin announcements visible to all users"""
    title = models.CharField(max_length=200)
    content = models.TextField()
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='announcements', blank=True, null=True, help_text="Leave empty for global announcement")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='announcements_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Notification(models.Model):
    """System notifications for users"""
    NOTIFICATION_TYPES = [
        ('announcement', 'Announcement'),
        ('activity', 'Activity'),
        ('membership', 'Membership'),
        ('feedback', 'Feedback'),
        ('participation', 'Participation'),
        ('system', 'System'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_notifications'
    )
    club = models.ForeignKey(
        'Club',
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
        help_text="Club associated with this notification"
    )
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    related_object_id = models.PositiveIntegerField(blank=True, null=True)
    read = models.BooleanField(default=False)
    read_at = models.DateTimeField(blank=True, null=True, help_text="When the notification was read")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"
    
    def mark_as_read(self):
        """Mark notification as read with timestamp"""
        if not self.read:
            self.read = True
            self.read_at = timezone.now()
            self.save()


class Feedback(models.Model):
    """User feedback and suggestions on activities"""
    FEEDBACK_TYPES = [
        ('bug', 'Bug Report'),
        ('suggestion', 'Suggestion'),
        ('complaint', 'Complaint'),
        ('praise', 'Praise'),
        ('other', 'Other'),
    ]
    
    FEEDBACK_STATUS = [
        ('new', 'New'),
        ('reviewed', 'Reviewed'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='feedback_submitted'
    )
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name='feedback_received',
        blank=True,
        null=True
    )
    type = models.CharField(max_length=20, choices=FEEDBACK_TYPES)
    title = models.CharField(max_length=200)
    content = models.TextField()
    email = models.EmailField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=FEEDBACK_STATUS, default='new')
    admin_response = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.type}"


class Report(models.Model):
    """Reports related to activities"""
    REPORT_TYPES = [
        ('behavior', 'Inappropriate Behavior'),
        ('spam', 'Spam'),
        ('offensive', 'Offensive Content'),
        ('fraud', 'Fraud'),
        ('other', 'Other'),
    ]
    
    REPORT_STATUS = [
        ('new', 'New'),
        ('reviewed', 'Reviewed'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='reports_filed'
    )
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name='reports_received',
        blank=True,
        null=True
    )
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name='reports_received',
        blank=True,
        null=True
    )
    type = models.CharField(max_length=20, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)
    place = models.CharField(max_length=200, blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    time = models.TimeField(blank=True, null=True, verbose_name="Start Time")
    end_time = models.TimeField(blank=True, null=True)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=REPORT_STATUS, default='new')
    admin_response = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        activity_title = self.activity.title if self.activity else "General Report"
        return f"{self.title} - {activity_title}"
