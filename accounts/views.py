# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction

from .forms import (
    JobseekerSignupForm, EmployerSignupForm, LoginForm,
    UserUpdateForm, JobseekerProfileForm, EmployerProfileForm,
    CustomPasswordChangeForm
)
from .models import JobseekerProfile, EmployerProfile

User = get_user_model()


# ---------------------------
#      USER REGISTRATION
# ---------------------------

def jobseeker_register(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = JobseekerSignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_jobseeker = True
            user.is_employer = False
            user.save()
            messages.success(request, "Account created successfully! Please login.")
            return redirect("accounts:login")
    else:
        form = JobseekerSignupForm()

    return render(request, "accounts/jobseeker_register.html", {"form": form})


def employer_register(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = EmployerSignupForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save(commit=False)
                user.is_employer = True
                user.is_jobseeker = False
                user.save()
                
                # Update the employer profile with company name
                company_name = form.cleaned_data.get('company_name')
                if hasattr(user, 'employer_profile'):
                    user.employer_profile.company_name = company_name
                    user.employer_profile.save()
                
            messages.success(request, "Employer account created successfully! Please login.")
            return redirect("accounts:login")
    else:
        form = EmployerSignupForm()

    return render(request, "accounts/employer_register.html", {"form": form})


# ---------------------------
#             LOGIN
# ---------------------------

def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")

            user = authenticate(request, username=username, password=password)

            if user:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                # Redirect to next parameter if available
                next_url = request.GET.get('next', 'accounts:dashboard')
                return redirect(next_url)
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, "accounts/login.html", {"form": form})


# ---------------------------
#            LOGOUT
# ---------------------------

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect("accounts:login")


# ---------------------------
#           DASHBOARD
# ---------------------------

@login_required
def dashboard(request):
    if request.user.is_employer:
        # Ensure employer profile exists
        EmployerProfile.objects.get_or_create(
            user=request.user,
            defaults={'company_name': request.user.username}
        )
        
        # Get employer specific data
        from jobs.models import Job, Application
        jobs = Job.objects.filter(company__owner=request.user).order_by('-posted_at')[:5]
        total_jobs = Job.objects.filter(company__owner=request.user).count()
        
        # Get recent applications
        job_ids = Job.objects.filter(company__owner=request.user).values_list('id', flat=True)
        recent_applications = Application.objects.filter(job_id__in=job_ids).order_by('-applied_at')[:5]
        total_applications = Application.objects.filter(job_id__in=job_ids).count()
        
        context = {
            'jobs': jobs,
            'total_jobs': total_jobs,
            'recent_applications': recent_applications,
            'total_applications': total_applications,
        }
        return render(request, "accounts/employer_dashboard.html", context)

    if request.user.is_jobseeker:
        # Ensure jobseeker profile exists
        JobseekerProfile.objects.get_or_create(user=request.user)
        
        # Get jobseeker specific data
        from jobs.models import Application, Job
        applications = Application.objects.filter(applicant=request.user).order_by('-applied_at')[:5]
        total_applications = Application.objects.filter(applicant=request.user).count()
        active_jobs_count = Job.objects.filter(is_published=True).count()
        
        context = {
            'applications': applications,
            'total_applications': total_applications,
            'active_jobs_count': active_jobs_count,
        }
        return render(request, "accounts/jobseeker_dashboard.html", context)

    # fallback (should not happen)
    return redirect("/")


# ---------------------------
#      PROFILE VIEWS
# ---------------------------

@login_required
def profile_view(request):
    """View user profile"""
    if request.user.is_jobseeker:
        # Get or create profile if it doesn't exist
        profile, created = JobseekerProfile.objects.get_or_create(user=request.user)
        return render(request, 'accounts/jobseeker_profile.html', {
            'profile': profile,
            'user': request.user
        })
    elif request.user.is_employer:
        # Get or create profile if it doesn't exist
        profile, created = EmployerProfile.objects.get_or_create(
            user=request.user,
            defaults={'company_name': request.user.username}
        )
        return render(request, 'accounts/employer_profile.html', {
            'profile': profile,
            'user': request.user
        })
    return redirect('accounts:dashboard')



@login_required
def profile_edit(request):
    """Edit user profile"""
    # Ensure profile exists
    if request.user.is_jobseeker:
        profile, created = JobseekerProfile.objects.get_or_create(user=request.user)
    else:
        profile, created = EmployerProfile.objects.get_or_create(
            user=request.user,
            defaults={'company_name': request.user.username}
        )
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        
        if request.user.is_jobseeker:
            profile_form = JobseekerProfileForm(
                request.POST,
                request.FILES,
                instance=profile
            )
        else:
            profile_form = EmployerProfileForm(
                request.POST,
                request.FILES,
                instance=profile
            )
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        
        if request.user.is_jobseeker:
            profile_form = JobseekerProfileForm(instance=profile)
        else:
            profile_form = EmployerProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'accounts/profile_edit.html', context)


@login_required
def change_password(request):
    """Change user password"""
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important to keep user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = CustomPasswordChangeForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})


@login_required
def account_settings(request):
    """Account settings page"""
    return render(request, 'accounts/account_settings.html')


@login_required
def delete_account(request):
    """Delete user account"""
    if request.method == 'POST':
        password = request.POST.get('password')
        user = authenticate(username=request.user.username, password=password)
        
        if user is not None:
            user.delete()
            messages.success(request, 'Your account has been deleted successfully.')
            return redirect('home')
        else:
            messages.error(request, 'Incorrect password. Account not deleted.')
            return redirect('accounts:account_settings')
    
    return redirect('accounts:account_settings')
