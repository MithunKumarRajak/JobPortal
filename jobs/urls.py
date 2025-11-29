from django.urls import path
from . import views

app_name = "jobs"

urlpatterns = [

    # JOB SEEKER ROUTES
    path("my/applications/", views.my_applications, name="my_applications"),

    # EMPLOYER ROUTES (separate namespace prefix)
    path("employer/dashboard/", views.employer_jobs, name="employer_dashboard"),
    path("employer/job/create/", views.job_create, name="job_create"),
    path("employer/job/<slug:slug>/edit/", views.job_edit, name="job_edit"),
    path("employer/job/<slug:slug>/delete/", views.job_delete, name="job_delete"),
    
    # Application Management
    path("employer/application/<int:application_id>/", views.view_application, name="view_application"),
    path("employer/application/<int:application_id>/update-status/", views.update_application_status, name="update_application_status"),

    # PUBLIC JOB ROUTES
    path("", views.job_list, name="job_list"),  # /jobs/
    path("<slug:slug>/", views.job_detail, name="job_detail"),  # /jobs/frontend-developer/
    path("<slug:slug>/apply/", views.apply_job, name="apply_job"),  # /jobs/frontend-developer/apply/
]
