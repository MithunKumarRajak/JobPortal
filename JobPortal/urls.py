from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from jobs.views import job_list

# Customize admin site
admin.site.site_header = "JobPortal Administration"
admin.site.site_title = "JobPortal Admin"
admin.site.index_title = "Welcome to JobPortal Admin Portal"

urlpatterns = [

    # Home
    path("", job_list, name="home"),

    # Accounts (custom views)
    path("accounts/", include("accounts.urls")),

    # Django built-in auth (login, logout, password reset)
    path("auth/", include("django.contrib.auth.urls")),

    # Jobs app
    path("jobs/", include("jobs.urls", namespace="jobs")),

    # Admin
    path("admin/", admin.site.urls),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
