# accounts/urls.py
from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    # Authentication
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Registration
    path("register/jobseeker/", views.jobseeker_register, name="jobseeker_register"),
    path("register/employer/", views.employer_register, name="employer_register"),

    # Dashboard
    path("dashboard/", views.dashboard, name="dashboard"),
    
    # Profile Management
    path("profile/", views.profile_view, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    
    # Account Settings
    path("settings/", views.account_settings, name="account_settings"),
    path("change-password/", views.change_password, name="change_password"),
    path("delete-account/", views.delete_account, name="delete_account"),
]
