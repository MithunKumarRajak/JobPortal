# jobs/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth import get_user_model
from django.db.models import Q, Count

from .models import Job, Company, Resume, Application
from .forms import JobForm, ResumeUploadForm, ApplyForm

User = get_user_model()


# JOB LIST + SEARCH + FILTER
def job_list(request):
    q = request.GET.get("q", "")
    location = request.GET.get("location", "")
    job_type = request.GET.get("job_type", "")
    
    jobs = Job.objects.filter(is_published=True).select_related('company').order_by("-posted_at")

    # Advanced search with Q objects
    if q:
        jobs = jobs.filter(
            Q(title__icontains=q) | 
            Q(description__icontains=q) |
            Q(company__name__icontains=q)
        )
    if location:
        jobs = jobs.filter(location__icontains=location)
    if job_type:
        jobs = jobs.filter(job_type=job_type)

    # Count total jobs
    total_jobs = jobs.count()
    
    # Pagination
    paginator = Paginator(jobs, 12)
    page = request.GET.get("page")
    jobs_page = paginator.get_page(page)

    context = {
        "jobs": jobs_page,
        "q": q,
        "location": location,
        "job_type": job_type,
        "total_jobs": total_jobs,
    }
    
    return render(request, "jobs/job_list.html", context)


# JOB DETAIL
def job_detail(request, slug):
    job = get_object_or_404(Job.objects.select_related('company'), slug=slug, is_published=True)
    
    # Check if user has already applied
    user_applied = False
    if request.user.is_authenticated:
        user_applied = Application.objects.filter(job=job, applicant=request.user).exists()
    
    # Get similar jobs
    similar_jobs = Job.objects.filter(
        is_published=True,
        job_type=job.job_type
    ).exclude(id=job.id)[:3]
    
    context = {
        "job": job,
        "user_applied": user_applied,
        "similar_jobs": similar_jobs,
    }
    
    return render(request, "jobs/job_detail.html", context)


# APPLY FOR JOB
@login_required
def apply_job(request, slug):
    job = get_object_or_404(Job, slug=slug, is_published=True)
    user = request.user

    # Check if user is employer
    if user.is_employer:
        messages.error(request, "Employers cannot apply for jobs. Please use a job seeker account.")
        return redirect("jobs:job_detail", slug=job.slug)

    # Check: prevent duplicate applications
    if Application.objects.filter(job=job, applicant=user).exists():
        messages.info(request, "You already applied to this job.")
        return redirect("jobs:job_detail", slug=job.slug)

    if request.method == "POST":
        resume_form = ResumeUploadForm(request.POST, request.FILES)
        apply_form = ApplyForm(request.POST)

        if resume_form.is_valid() and apply_form.is_valid():
            resume = resume_form.save(commit=False)
            resume.user = user
            resume.save()

            application = apply_form.save(commit=False)
            application.job = job
            application.applicant = user
            application.resume = resume
            application.save()

            messages.success(request, "Your application has been submitted successfully!")
            return redirect("jobs:job_detail", slug=job.slug)
    else:
        resume_form = ResumeUploadForm()
        apply_form = ApplyForm()

    return render(request, "jobs/apply.html", {
        "job": job,
        "resume_form": resume_form,
        "apply_form": apply_form,
    })


# EMPLOYER JOB LIST (Dashboard)
@login_required
def employer_jobs(request):
    if not request.user.is_employer:
        messages.error(request, "You do not have permission for this action.")
        return redirect("/")

    # Get or create company for the employer
    company, created = Company.objects.get_or_create(
        owner=request.user,
        defaults={
            'name': request.user.employer_profile.company_name if hasattr(request.user, 'employer_profile') else request.user.username
        }
    )

    # Get jobs with application count
    jobs = Job.objects.filter(company=company).annotate(
        application_count=Count('applications')
    ).order_by("-posted_at")
    
    # Get application statistics
    total_applications = Application.objects.filter(job__company=company).count()
    pending_applications = Application.objects.filter(
        job__company=company, 
        status='received'
    ).count()
    
    # Recent applications
    recent_applications = Application.objects.filter(
        job__company=company
    ).select_related('job', 'applicant').order_by('-applied_at')[:10]

    context = {
        "jobs": jobs,
        "company": company,
        "total_applications": total_applications,
        "pending_applications": pending_applications,
        "recent_applications": recent_applications,
    }

    return render(request, "jobs/employer_jobs.html", context)


# EMPLOYER: CREATE JOB
@login_required
def job_create(request):
    if not request.user.is_employer:
        messages.error(request, "Only employers can post jobs.")
        return redirect("/")

    # Get or create company
    company, created = Company.objects.get_or_create(
        owner=request.user,
        defaults={
            'name': request.user.employer_profile.company_name if hasattr(request.user, 'employer_profile') else request.user.username
        }
    )

    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.company = company
            job.save()
            messages.success(request, "Job posted successfully!")
        return redirect("jobs:employer_dashboard")
    else:
        form = JobForm()

    return render(request, "jobs/job_form.html", {"form": form, "company": company})


# EMPLOYER: EDIT JOB
@login_required
def job_edit(request, slug):
    if not request.user.is_employer:
        messages.error(request, "You do not have permission.")
        return redirect("/")

    job = get_object_or_404(Job, slug=slug)

    # Ensure only owner can edit
    if job.company.owner != request.user:
        messages.error(request, "Unauthorized access.")
        return redirect("jobs:employer_dashboard")

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, "Job updated successfully!")
        return redirect("jobs:employer_dashboard")
    else:
        form = JobForm(instance=job)

    return render(request, "jobs/job_form.html", {"form": form, "job": job})


# EMPLOYER: DELETE JOB
@login_required
def job_delete(request, slug):
    if not request.user.is_employer:
        messages.error(request, "Unauthorized.")
        return redirect("/")

    job = get_object_or_404(Job, slug=slug)

    if job.company.owner != request.user:
        messages.error(request, "Unauthorized action.")
        return redirect("jobs:employer_dashboard")

    job.delete()
    messages.success(request, "Job deleted successfully.")
    return redirect("jobs:employer_dashboard")


# Job Seeker: My Applications
@login_required
def my_applications(request):
    if not request.user.is_jobseeker:
        messages.error(request, "This page is only for job seekers.")
        return redirect("/")
    
    applications = Application.objects.filter(
        applicant=request.user
    ).select_related('job', 'job__company').order_by('-applied_at')
    
    # Statistics
    total_applications = applications.count()
    pending = applications.filter(status='received').count()
    reviewed = applications.filter(status='reviewed').count()
    interview = applications.filter(status='interview').count()
    offer = applications.filter(status='offer').count()
    hired = applications.filter(status='hired').count()
    rejected = applications.filter(status='rejected').count()
    
    context = {
        'applications': applications,
        'total_applications': total_applications,
        'pending': pending,
        'reviewed': reviewed,
        'interview': interview,
        'offer': offer,
        'hired': hired,
        'rejected': rejected,
    }
    
    return render(request, 'jobs/my_applications.html', context)


# Employer: View Application Details
@login_required
def view_application(request, application_id):
    if not request.user.is_employer:
        messages.error(request, "Unauthorized access.")
        return redirect("/")
    
    application = get_object_or_404(
        Application.objects.select_related('job', 'applicant', 'resume'),
        id=application_id
    )
    
    # Verify employer owns the job
    if application.job.company.owner != request.user:
        messages.error(request, "Unauthorized access.")
        return redirect("jobs:employer_dashboard")
    
    return render(request, 'jobs/application_detail.html', {'application': application})


# Employer: Update Application Status
@login_required
def update_application_status(request, application_id):
    if not request.user.is_employer or request.method != 'POST':
        messages.error(request, "Unauthorized.")
        return redirect("/")
    
    application = get_object_or_404(Application, id=application_id)
    
    # Verify employer owns the job
    if application.job.company.owner != request.user:
        messages.error(request, "Unauthorized access.")
        return redirect("jobs:employer_dashboard")
    
    new_status = request.POST.get('status')
    if new_status in dict(Application.STATUS_CHOICES):
        application.status = new_status
        application.save()
        messages.success(request, f"Application status updated to '{application.get_status_display()}'")
    
    return redirect('jobs:view_application', application_id=application.id)
