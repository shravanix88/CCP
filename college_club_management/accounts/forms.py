from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.validators import RegexValidator, EmailValidator
from django.core.exceptions import ValidationError
import re
from .models import User


# Custom validators
phone_validator = RegexValidator(
    regex=r'^[\d\s\-\+\(\)]{7,15}$',
    message='Enter a valid phone number (7-15 digits, may include +, -, spaces, parentheses)'
)

student_id_validator = RegexValidator(
    regex=r'^[A-Za-z0-9\-]{3,20}$',
    message='Student ID must be 3-20 alphanumeric characters (letters, numbers, hyphens only)'
)

name_validator = RegexValidator(
    regex=r'^[A-Za-z\s\-\.\']{2,}$',
    message='Name must contain only letters, spaces, hyphens, apostrophes, and periods (min 2 characters)'
)

username_validator = RegexValidator(
    regex=r'^[A-Za-z][A-Za-z0-9_]{2,29}$',
    message='Username must start with a letter, be 3-30 characters, and contain only letters, numbers, and underscores'
)


def validate_password_strength(password):
    """Validate password has minimum requirements"""
    if len(password) < 8:
        raise ValidationError('Password must be at least 8 characters long')
    if not re.search(r'[A-Za-z]', password):
        raise ValidationError('Password must contain at least one letter')
    if not re.search(r'\d', password):
        raise ValidationError('Password must contain at least one number')
    return password


class UserRegistrationForm(UserCreationForm):
    """Registration form for regular club members - basic info only"""
    email = forms.EmailField(
        required=True, 
        label="Email Address",
        validators=[EmailValidator(message='Enter a valid email address (e.g., user@example.com)')]
    )
    first_name = forms.CharField(
        max_length=30, 
        required=True, 
        label="First Name",
        validators=[name_validator]
    )
    last_name = forms.CharField(
        max_length=150, 
        required=True, 
        label="Last Name",
        validators=[name_validator]
    )
    student_id = forms.CharField(
        max_length=20, 
        required=True, 
        label="Student ID",
        validators=[student_id_validator]
    )
    phone = forms.CharField(
        max_length=15, 
        required=False, 
        label="Phone Number (Optional)",
        validators=[phone_validator]
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'student_id', 'phone', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
        # Customize password field help text
        self.fields['password1'].help_text = 'At least 8 characters with letters and numbers'
        self.fields['password2'].help_text = 'Confirm your password'
    
    def clean_username(self):
        """Validate username format and uniqueness"""
        username = self.cleaned_data.get('username', '').strip()
        if not re.match(r'^[A-Za-z][A-Za-z0-9_]{2,29}$', username):
            raise ValidationError('Username must start with a letter, be 3-30 characters, and contain only letters, numbers, and underscores')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('This username is already taken')
        return username
    
    def clean_email(self):
        """Validate email format and uniqueness"""
        email = self.cleaned_data.get('email', '').strip().lower()
        if not email:
            raise ValidationError('Email is required')
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('This email address is already registered')
        return email
    
    def clean_student_id(self):
        """Validate student ID uniqueness"""
        student_id = self.cleaned_data.get('student_id', '').strip().upper()
        if User.objects.filter(student_id__iexact=student_id).exists():
            raise ValidationError('This Student ID is already registered')
        return student_id
    
    def clean_phone(self):
        """Clean and validate phone number (must be exactly 10 digits)"""
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            digits_only = re.sub(r'\D', '', phone)
            if len(digits_only) != 10:
                raise ValidationError('Phone number must be exactly 10 digits')
        return phone
    
    def clean_password1(self):
        """Validate password strength"""
        password = self.cleaned_data.get('password1', '')
        return validate_password_strength(password)
    
    def clean(self):
        """Cross-field validation"""
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Passwords do not match')
        
        return cleaned_data
    
    def save(self, commit=True):
        """Ensure user is saved as a member"""
        user = super().save(commit=False)
        user.role = 'member'  # Enforce member role
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'


class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=30,
        required=True,
        validators=[name_validator]
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        validators=[name_validator]
    )
    email = forms.EmailField(
        required=True,
        validators=[EmailValidator(message='Enter a valid email address')]
    )
    phone = forms.CharField(
        max_length=15,
        required=False,
        validators=[phone_validator]
    )
    bio = forms.CharField(
        widget=forms.Textarea,
        max_length=500,
        required=False,
        help_text='Maximum 500 characters'
    )
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'bio', 'profile_picture']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name != 'profile_picture':
                field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
            else:
                field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg'
    
    def clean_email(self):
        """Validate email uniqueness (excluding current user)"""
        email = self.cleaned_data.get('email', '').strip().lower()
        user_id = self.instance.pk if self.instance else None
        if User.objects.filter(email__iexact=email).exclude(pk=user_id).exists():
            raise ValidationError('This email address is already in use')
        return email
    
    def clean_phone(self):
        """Clean and validate phone number (must be exactly 10 digits)"""
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            digits_only = re.sub(r'\D', '', phone)
            if len(digits_only) != 10:
                raise ValidationError('Phone number must be exactly 10 digits')
        return phone
    
    def clean_bio(self):
        """Validate bio length"""
        bio = self.cleaned_data.get('bio', '').strip()
        if len(bio) > 500:
            raise ValidationError('Bio must not exceed 500 characters')
        return bio
    
    def clean_profile_picture(self):
        """Validate profile picture"""
        picture = self.cleaned_data.get('profile_picture')
        if picture:
            # Check file size (max 5MB)
            if hasattr(picture, 'size') and picture.size > 5 * 1024 * 1024:
                raise ValidationError('Image file size must be less than 5MB')
            # Check file extension
            if hasattr(picture, 'name'):
                valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
                ext = picture.name.lower().split('.')[-1] if '.' in picture.name else ''
                if f'.{ext}' not in valid_extensions:
                    raise ValidationError('Only JPG, JPEG, PNG, GIF, and WEBP images are allowed')
        return picture


class ClubLeaderRegistrationForm(UserCreationForm):
    """Registration form specifically for club leaders with club info"""
    email = forms.EmailField(
        required=True, 
        label="Email Address",
        validators=[EmailValidator(message='Enter a valid email address (e.g., user@example.com)')]
    )
    first_name = forms.CharField(
        max_length=30, 
        required=True, 
        label="First Name",
        validators=[name_validator]
    )
    last_name = forms.CharField(
        max_length=150, 
        required=True, 
        label="Last Name",
        validators=[name_validator]
    )
    student_id = forms.CharField(
        max_length=20, 
        required=True, 
        label="Student ID",
        validators=[student_id_validator]
    )
    phone = forms.CharField(
        max_length=15, 
        required=False, 
        label="Phone Number (Optional)",
        validators=[phone_validator]
    )
    
    club_name = forms.CharField(
        max_length=100,
        required=True,
        label="Club Name",
        help_text="Name of the club you want to create or lead (3-100 characters)"
    )
    club_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        required=True,
        label="Club Description",
        help_text="Describe the purpose and goals of your club (minimum 20 characters)",
        max_length=2000
    )
    leadership_reason = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        required=True,
        label="Why do you want to become a club leader?",
        help_text="Explain your leadership experience and vision for this club (minimum 20 characters)",
        max_length=2000
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'student_id', 'phone', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Style all fields
        for field_name, field in self.fields.items():
            if field_name in ['club_description', 'leadership_reason']:
                field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent'
            else:
                field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent'
        
        # Customize password field help text
        self.fields['password1'].help_text = 'At least 8 characters with letters and numbers'
        self.fields['password2'].help_text = 'Confirm your password'
    
    def clean_username(self):
        """Validate username format and uniqueness"""
        username = self.cleaned_data.get('username', '').strip()
        if not re.match(r'^[A-Za-z][A-Za-z0-9_]{2,29}$', username):
            raise ValidationError('Username must start with a letter, be 3-30 characters, and contain only letters, numbers, and underscores')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('This username is already taken')
        return username
    
    def clean_email(self):
        """Validate email format and uniqueness"""
        email = self.cleaned_data.get('email', '').strip().lower()
        if not email:
            raise ValidationError('Email is required')
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('This email address is already registered')
        return email
    
    def clean_student_id(self):
        """Validate student ID uniqueness"""
        student_id = self.cleaned_data.get('student_id', '').strip().upper()
        if User.objects.filter(student_id__iexact=student_id).exists():
            raise ValidationError('This Student ID is already registered')
        return student_id
    
    def clean_phone(self):
        """Clean and validate phone number (must be exactly 10 digits)"""
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            digits_only = re.sub(r'\D', '', phone)
            if len(digits_only) != 10:
                raise ValidationError('Phone number must be exactly 10 digits')
        return phone
    
    def clean_password1(self):
        """Validate password strength"""
        password = self.cleaned_data.get('password1', '')
        return validate_password_strength(password)
    
    def clean_club_name(self):
        """Validate club name"""
        club_name = self.cleaned_data.get('club_name', '').strip()
        if len(club_name) < 3:
            raise ValidationError('Club name must be at least 3 characters long')
        if len(club_name) > 100:
            raise ValidationError('Club name must not exceed 100 characters')
        if not re.match(r'^[A-Za-z0-9\s\-&\'\.]+$', club_name):
            raise ValidationError('Club name can only contain letters, numbers, spaces, hyphens, ampersands, apostrophes, and periods')
        return club_name
    
    def clean_club_description(self):
        """Validate club description"""
        description = self.cleaned_data.get('club_description', '').strip()
        if len(description) < 20:
            raise ValidationError('Club description must be at least 20 characters long')
        return description
    
    def clean_leadership_reason(self):
        """Validate leadership reason"""
        reason = self.cleaned_data.get('leadership_reason', '').strip()
        if len(reason) < 20:
            raise ValidationError('Please provide a more detailed explanation (at least 20 characters)')
        return reason
    
    def clean(self):
        """Cross-field validation"""
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Passwords do not match')
        
        return cleaned_data
    
    def save(self, commit=True):
        """Save user as pending leader and create application"""
        from .models import LeaderApplication
        
        user = super().save(commit=False)
        user.role = 'member'  # Start as member, pending approval
        
        club_name = self.cleaned_data.get('club_name')
        club_description = self.cleaned_data.get('club_description')
        leadership_reason = self.cleaned_data.get('leadership_reason')
        
        if commit:
            user.save()
            # Create leader application with club info in the reason field
            application_text = f"Club Name: {club_name}\n\nClub Description: {club_description}\n\nLeadership Reason: {leadership_reason}"
            LeaderApplication.objects.create(
                user=user,
                reason=application_text,
                status='pending'
            )
        
        return user


class LeaderLoginForm(AuthenticationForm):
    """Login form for club leaders with leader-specific styling"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent'
