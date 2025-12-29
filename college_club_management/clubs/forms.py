from django import forms
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from datetime import date, timedelta
import re
from .models import Club, Activity, Announcement, Notification
from .models import Suggestion


class ClubForm(forms.ModelForm):
    name = forms.CharField(
        max_length=100,
        min_length=3,
        help_text='Club name must be 3-100 characters'
    )
    description = forms.CharField(
        widget=forms.Textarea,
        min_length=20,
        max_length=2000,
        help_text='Description must be 20-2000 characters'
    )
    
    class Meta:
        model = Club
        fields = ['name', 'description', 'logo']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name != 'logo':
                field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
            else:
                field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg'
    
    def clean_name(self):
        """Validate club name"""
        name = self.cleaned_data.get('name', '').strip()
        if len(name) < 3:
            raise ValidationError('Club name must be at least 3 characters long')
        if not re.match(r'^[A-Za-z0-9\s\-&\'\.]+$', name):
            raise ValidationError('Club name can only contain letters, numbers, spaces, hyphens, ampersands, apostrophes, and periods')
        # Check uniqueness (excluding current instance if editing)
        existing = Club.objects.filter(name__iexact=name)
        if self.instance and self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise ValidationError('A club with this name already exists')
        return name
    
    def clean_description(self):
        """Validate description"""
        description = self.cleaned_data.get('description', '').strip()
        if len(description) < 20:
            raise ValidationError('Description must be at least 20 characters long')
        return description
    
    def clean_logo(self):
        """Validate logo image"""
        logo = self.cleaned_data.get('logo')
        if logo:
            # Check file size (max 5MB)
            if hasattr(logo, 'size') and logo.size > 5 * 1024 * 1024:
                raise ValidationError('Logo file size must be less than 5MB')
            # Check file extension
            if hasattr(logo, 'name'):
                valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
                ext = logo.name.lower().split('.')[-1] if '.' in logo.name else ''
                if f'.{ext}' not in valid_extensions:
                    raise ValidationError('Only JPG, JPEG, PNG, GIF, and WEBP images are allowed')
        return logo


class ActivityForm(forms.ModelForm):
    title = forms.CharField(
        max_length=200,
        min_length=3,
        help_text='Title must be 3-200 characters'
    )
    description = forms.CharField(
        widget=forms.Textarea,
        min_length=10,
        max_length=2000,
        help_text='Description must be 10-2000 characters'
    )
    location = forms.CharField(
        max_length=200,
        min_length=2,
        help_text='Location is required'
    )
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        help_text='Select activity date'
    )
    start_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        required=False
    )
    end_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        required=False
    )
    max_participants = forms.IntegerField(
        min_value=0,
        max_value=10000,
        initial=0,
        help_text='0 means unlimited participants'
    )
    
    class Meta:
        model = Activity
        fields = ['title', 'description', 'date', 'start_time', 'end_time', 'location', 'max_participants', 'image']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Populate start_time and end_time if instance exists
        if self.instance and self.instance.pk:
            self.fields['start_time'].initial = self.instance.start_time
            self.fields['end_time'].initial = self.instance.end_time
        
        for field_name, field in self.fields.items():
            if field_name != 'image':
                field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
            else:
                field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg'
    
    def clean_title(self):
        """Validate activity title"""
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 3:
            raise ValidationError('Title must be at least 3 characters long')
        return title
    
    def clean_description(self):
        """Validate description"""
        description = self.cleaned_data.get('description', '').strip()
        if len(description) < 10:
            raise ValidationError('Description must be at least 10 characters long')
        return description
    
    def clean_location(self):
        """Validate location"""
        location = self.cleaned_data.get('location', '').strip()
        if len(location) < 2:
            raise ValidationError('Location must be at least 2 characters long')
        return location
    
    def clean_date(self):
        """Validate activity date"""
        activity_date = self.cleaned_data.get('date')
        if activity_date:
            # Allow dates from yesterday (for ongoing activities) to 2 years in the future
            min_date = date.today() - timedelta(days=1)
            max_date = date.today() + timedelta(days=730)
            if activity_date < min_date:
                raise ValidationError('Activity date cannot be in the past')
            if activity_date > max_date:
                raise ValidationError('Activity date cannot be more than 2 years in the future')
        return activity_date
    
    def clean_max_participants(self):
        """Validate max participants"""
        max_participants = self.cleaned_data.get('max_participants', 0)
        if max_participants < 0:
            raise ValidationError('Maximum participants cannot be negative')
        if max_participants > 10000:
            raise ValidationError('Maximum participants cannot exceed 10,000')
        return max_participants
    
    def clean_image(self):
        """Validate activity image"""
        image = self.cleaned_data.get('image')
        if image:
            # Check file size (max 5MB)
            if hasattr(image, 'size') and image.size > 5 * 1024 * 1024:
                raise ValidationError('Image file size must be less than 5MB')
            # Check file extension
            if hasattr(image, 'name'):
                valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
                ext = image.name.lower().split('.')[-1] if '.' in image.name else ''
                if f'.{ext}' not in valid_extensions:
                    raise ValidationError('Only JPG, JPEG, PNG, GIF, and WEBP images are allowed')
        return image
    
    def clean(self):
        """Cross-field validation"""
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        
        # Validate that end time is after start time
        if start_time and end_time and end_time <= start_time:
            self.add_error('end_time', 'End time must be after start time')
        
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.start_time = self.cleaned_data.get('start_time')
        instance.end_time = self.cleaned_data.get('end_time')
        if commit:
            instance.save()
        return instance

# Suggestion form for members to submit ideas
class SuggestionForm(forms.ModelForm):
    content = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Share your idea or suggestion for your club...'}),
        min_length=5,
        max_length=1000,
        help_text='Suggestion must be 5-1000 characters.'
    )

    class Meta:
        model = Suggestion
        fields = ['content']


class AnnouncementForm(forms.ModelForm):
    title = forms.CharField(
        max_length=200,
        min_length=3,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Announcement title (3-200 characters)'
        })
    )
    content = forms.CharField(
        min_length=10,
        max_length=5000,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'rows': 4,
            'placeholder': 'What would you like to announce? (10-5000 characters)'
        })
    )
    
    class Meta:
        model = Announcement
        fields = ['title', 'content']
    
    def clean_title(self):
        """Validate announcement title"""
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 3:
            raise ValidationError('Title must be at least 3 characters long')
        return title
    
    def clean_content(self):
        """Validate announcement content"""
        content = self.cleaned_data.get('content', '').strip()
        if len(content) < 10:
            raise ValidationError('Content must be at least 10 characters long')
        return content


class NotificationForm(forms.ModelForm):
    title = forms.CharField(
        max_length=200,
        min_length=3,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Notification title (3-200 characters)'
        })
    )
    message = forms.CharField(
        min_length=5,
        max_length=2000,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'rows': 4,
            'placeholder': 'Notification message (5-2000 characters)'
        })
    )
    
    class Meta:
        model = Notification
        fields = ['type', 'title', 'message']
        widgets = {
            'type': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
            }),
        }
    
    def clean_title(self):
        """Validate notification title"""
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 3:
            raise ValidationError('Title must be at least 3 characters long')
        return title
    
    def clean_message(self):
        """Validate notification message"""
        message = self.cleaned_data.get('message', '').strip()
        if len(message) < 5:
            raise ValidationError('Message must be at least 5 characters long')
        return message


class LeaderNotificationForm(forms.Form):
    """Form for club leaders to send notifications to all users"""
    title = forms.CharField(
        max_length=200,
        min_length=3,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent',
            'placeholder': 'Notification title (3-200 characters)'
        })
    )
    message = forms.CharField(
        min_length=5,
        max_length=2000,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent',
            'rows': 4,
            'placeholder': 'Notification message (5-2000 characters)'
        })
    )
    
    def clean_title(self):
        """Validate notification title"""
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 3:
            raise ValidationError('Title must be at least 3 characters long')
        return title
    
    def clean_message(self):
        """Validate notification message"""
        message = self.cleaned_data.get('message', '').strip()
        if len(message) < 5:
            raise ValidationError('Message must be at least 5 characters long')
        return message
