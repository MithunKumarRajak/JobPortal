from django.contrib import admin
from .models import Company, Job, Resume, Application


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'website']
    search_fields = ['name', 'owner__username', 'owner__email']
    list_filter = ['owner']
    readonly_fields = []


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'location', 'job_type', 'is_published', 'posted_at']
    list_filter = ['job_type', 'is_published', 'posted_at']
    search_fields = ['title', 'description', 'company__name', 'location']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['posted_at']
    date_hierarchy = 'posted_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('company', 'title', 'slug', 'description')
        }),
        ('Job Details', {
            'fields': ('location', 'job_type', 'vacancy', 'application_deadline')
        }),
        ('Salary Information', {
            'fields': ('salary_min', 'salary_max'),
            'classes': ('collapse',)
        }),
        ('Publication', {
            'fields': ('is_published', 'posted_at')
        }),
    )


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['user', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['uploaded_at']
    date_hierarchy = 'uploaded_at'


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['applicant', 'job', 'status', 'applied_at']
    list_filter = ['status', 'applied_at']
    search_fields = ['applicant__username', 'applicant__email', 'job__title']
    readonly_fields = ['applied_at']
    date_hierarchy = 'applied_at'
    
    fieldsets = (
        ('Application Info', {
            'fields': ('job', 'applicant', 'resume')
        }),
        ('Cover Letter', {
            'fields': ('cover_letter',),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('status', 'applied_at')
        }),
    )
    
    actions = ['mark_as_reviewed', 'mark_as_shortlisted', 'mark_as_rejected']
    
    def mark_as_reviewed(self, request, queryset):
        queryset.update(status='reviewed')
    mark_as_reviewed.short_description = "Mark selected as Reviewed"
    
    def mark_as_shortlisted(self, request, queryset):
        queryset.update(status='shortlisted')
    mark_as_shortlisted.short_description = "Mark selected as Shortlisted"
    
    def mark_as_rejected(self, request, queryset):
        queryset.update(status='rejected')
    mark_as_rejected.short_description = "Mark selected as Rejected"
