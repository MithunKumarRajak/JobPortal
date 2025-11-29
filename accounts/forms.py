# accounts/forms.py
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import JobseekerProfile, EmployerProfile

User = get_user_model()


class JobseekerSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "password1", "password2"]


class EmployerSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    company_name = forms.CharField(max_length=255, required=True)
    
    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "password1", "password2"]


class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)


# Profile Update Forms
class UserUpdateForm(forms.ModelForm):
    """Update basic user information"""
    email = forms.EmailField()
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']


class JobseekerProfileForm(forms.ModelForm):
    """Form for updating jobseeker profile"""
    skills = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'e.g., Python, Django, JavaScript, React'}),
        required=False,
        help_text="Enter your skills separated by commas"
    )
    
    class Meta:
        model = JobseekerProfile
        fields = [
            'profile_picture', 'phone', 'location', 'bio',
            'skills', 'experience_years', 'education', 'current_position',
            'linkedin_url', 'github_url', 'portfolio_url',
            'expected_salary', 'job_type_preference'
        ]
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us about yourself...'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, Country'}),
            'phone': forms.TextInput(attrs={'placeholder': '+1 234 567 8900'}),
            'education': forms.TextInput(attrs={'placeholder': 'e.g., Bachelor in Computer Science'}),
            'current_position': forms.TextInput(attrs={'placeholder': 'e.g., Senior Developer'}),
            'linkedin_url': forms.URLInput(attrs={'placeholder': 'https://linkedin.com/in/yourprofile'}),
            'github_url': forms.URLInput(attrs={'placeholder': 'https://github.com/yourusername'}),
            'portfolio_url': forms.URLInput(attrs={'placeholder': 'https://yourportfolio.com'}),
        }


class EmployerProfileForm(forms.ModelForm):
    """Form for updating employer profile"""
    
    class Meta:
        model = EmployerProfile
        fields = [
            'profile_picture', 'company_name', 'company_logo', 'company_website',
            'company_description', 'industry', 'company_size',
            'phone', 'location', 'linkedin_url', 'twitter_url'
        ]
        widgets = {
            'company_description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your company...'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, Country'}),
            'phone': forms.TextInput(attrs={'placeholder': '+1 234 567 8900'}),
            'company_website': forms.URLInput(attrs={'placeholder': 'https://yourcompany.com'}),
            'linkedin_url': forms.URLInput(attrs={'placeholder': 'https://linkedin.com/company/yourcompany'}),
            'twitter_url': forms.URLInput(attrs={'placeholder': 'https://twitter.com/yourcompany'}),
        }


class CustomPasswordChangeForm(PasswordChangeForm):
    """Custom password change form with better styling support"""
    pass
