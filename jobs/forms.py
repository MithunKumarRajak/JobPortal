# jobs/forms.py
from django import forms
from .models import Job, Resume, Application


# -----------------------------
# EMPLOYER JOB CREATE / EDIT FORM
# -----------------------------
class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title",
            "description",
            "location",
            "job_type",
            "salary_min",
            "salary_max",
            "vacancy",
            "application_deadline",
            "is_published",
        ]


# -----------------------------
# RESUME UPLOAD FORM
# -----------------------------
class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ["file"]


# -----------------------------
# JOB APPLICATION FORM
# -----------------------------
class ApplyForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["cover_letter"]
