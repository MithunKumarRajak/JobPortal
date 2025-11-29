# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class User(AbstractUser):
    is_employer = models.BooleanField(default=False)
    is_jobseeker = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        # ensure at least one role
        if not (self.is_employer or self.is_jobseeker):
            self.is_jobseeker = True
        super().save(*args, **kwargs)


class JobseekerProfile(models.Model):
    """Extended profile for job seekers"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='jobseeker_profile')
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=255, blank=True)
    bio = models.TextField(max_length=500, blank=True, help_text="Brief description about yourself")
    
    # Professional Details
    skills = models.TextField(blank=True, help_text="Comma-separated skills")
    experience_years = models.PositiveIntegerField(default=0, help_text="Years of experience")
    education = models.CharField(max_length=255, blank=True)
    current_position = models.CharField(max_length=255, blank=True)
    
    # Social Links
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    
    # Preferences
    expected_salary = models.IntegerField(blank=True, null=True)
    job_type_preference = models.CharField(max_length=50, blank=True, 
                                          choices=[
                                              ('FT', 'Full-Time'),
                                              ('PT', 'Part-Time'),
                                              ('CT', 'Contract'),
                                              ('FL', 'Freelance'),
                                              ('IN', 'Internship'),
                                              ('RE', 'Remote'),
                                              ('TM', 'Temporary'),
                                              ('ANY', 'Any')
                                          ])
    
    # Meta
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    @property
    def completion_percentage(self):
        """Calculate profile completion percentage"""
        fields = [
            self.profile_picture, self.phone, self.location, self.bio,
            self.skills, self.education, self.current_position,
            self.linkedin_url, self.expected_salary
        ]
        filled = sum(1 for field in fields if field)
        return int((filled / len(fields)) * 100)


class EmployerProfile(models.Model):
    """Extended profile for employers/companies"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employer_profile')
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    
    # Company Information
    company_name = models.CharField(max_length=255)
    company_logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    company_website = models.URLField(blank=True)
    company_description = models.TextField(blank=True)
    industry = models.CharField(max_length=255, blank=True)
    company_size = models.CharField(max_length=50, blank=True,
                                   choices=[
                                       ('1-10', '1-10 employees'),
                                       ('11-50', '11-50 employees'),
                                       ('51-200', '51-200 employees'),
                                       ('201-500', '201-500 employees'),
                                       ('501+', '501+ employees')
                                   ])
    
    # Contact Information
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=255, blank=True)
    
    # Social Links
    linkedin_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    
    # Meta
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False, help_text="Company verification status")
    
    def __str__(self):
        return f"{self.company_name} Profile"
    
    @property
    def completion_percentage(self):
        """Calculate profile completion percentage"""
        fields = [
            self.company_logo, self.company_website, self.company_description,
            self.industry, self.company_size, self.phone, self.location,
            self.linkedin_url
        ]
        filled = sum(1 for field in fields if field)
        return int((filled / len(fields)) * 100)


# Signal to automatically create profiles when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create appropriate profile when a new user is created"""
    if created:
        if instance.is_jobseeker:
            JobseekerProfile.objects.get_or_create(user=instance)
        if instance.is_employer:
            # For employer, we need company_name. We'll handle this in the registration view
            # or create with a default and let them edit later
            EmployerProfile.objects.get_or_create(
                user=instance,
                defaults={'company_name': instance.username}
            )


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save profile whenever user is saved"""
    if instance.is_jobseeker and hasattr(instance, 'jobseeker_profile'):
        instance.jobseeker_profile.save()
    if instance.is_employer and hasattr(instance, 'employer_profile'):
        instance.employer_profile.save()
