# accounts/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, JobseekerProfile, EmployerProfile


class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_jobseeker', 'is_employer', 'is_staff']
    list_filter = ['is_jobseeker', 'is_employer', 'is_staff', 'is_active']
    
    fieldsets = UserAdmin.fieldsets + (
        ('User Type', {'fields': ('is_jobseeker', 'is_employer')}),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('User Type', {'fields': ('is_jobseeker', 'is_employer')}),
    )


class JobseekerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'location', 'experience_years', 'completion_percentage', 'updated_at']
    search_fields = ['user__username', 'user__email', 'location', 'skills']
    list_filter = ['job_type_preference', 'experience_years']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Personal Information', {
            'fields': ('profile_picture', 'phone', 'location', 'bio')
        }),
        ('Professional Details', {
            'fields': ('skills', 'experience_years', 'education', 'current_position')
        }),
        ('Social Links', {
            'fields': ('linkedin_url', 'github_url', 'portfolio_url')
        }),
        ('Preferences', {
            'fields': ('expected_salary', 'job_type_preference')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class EmployerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'company_name', 'industry', 'company_size', 'is_verified', 'completion_percentage', 'updated_at']
    search_fields = ['user__username', 'user__email', 'company_name', 'industry']
    list_filter = ['is_verified', 'company_size', 'industry']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Company Information', {
            'fields': ('company_name', 'company_logo', 'company_website', 'company_description', 'industry', 'company_size')
        }),
        ('Contact Information', {
            'fields': ('profile_picture', 'phone', 'location')
        }),
        ('Social Links', {
            'fields': ('linkedin_url', 'twitter_url')
        }),
        ('Verification', {
            'fields': ('is_verified',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


admin.site.register(User, CustomUserAdmin)
admin.site.register(JobseekerProfile, JobseekerProfileAdmin)
admin.site.register(EmployerProfile, EmployerProfileAdmin)
