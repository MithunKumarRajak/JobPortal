from django.conf import settings
from django.utils.text import slugify
from django.db import models


class Company(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='companies', null=True, blank=True)
    name = models.CharField(max_length=255)
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)

    class Meta:
        verbose_name_plural = "Companies"

    def __str__(self):
        return self.name



class Job(models.Model):
    FULL_TIME = 'FT'
    PART_TIME = 'PT'
    CONTRACT = 'CT'
    FREELANCE = 'FL'
    INTERNSHIP = 'IN'
    REMOTE = 'RE'
    TEMPORARY = 'TM'

    JOB_TYPE_CHOICES = [
        (FULL_TIME, 'Full-time'),
        (PART_TIME, 'Part-time'),
        (CONTRACT, 'Contract'),
        (FREELANCE, 'Freelance'),
        (INTERNSHIP, 'Internship'),
        (REMOTE, 'Remote'),
        (TEMPORARY, 'Temporary'),
    ]

    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name='jobs'
    )
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    description = models.TextField()
    location = models.CharField(max_length=255)
    job_type = models.CharField(
        max_length=2, choices=JOB_TYPE_CHOICES, default=FULL_TIME
    )
    salary_min = models.IntegerField(blank=True, null=True)
    salary_max = models.IntegerField(blank=True, null=True)
    is_published = models.BooleanField(default=True)
    posted_at = models.DateTimeField(auto_now_add=True)
    vacancy = models.PositiveIntegerField(default=1)
    application_deadline = models.DateField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            i = 1
            # Ensure unique slug
            while Job.objects.filter(slug=slug).exists():
                slug = f"{base}-{i}"
                i += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def salary_range(self):
        """Return formatted salary range in INR"""
        if self.salary_min and self.salary_max:
            return f"₹{self.salary_min:,} - ₹{self.salary_max:,}"
        elif self.salary_min:
            return f"₹{self.salary_min:,}+"
        elif self.salary_max:
            return f"Up to ₹{self.salary_max:,}"
        return None

    def __str__(self):
        return self.title


class Resume(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             on_delete=models.CASCADE)
    file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Resume ({self.user.username})"


class Application(models.Model):
    STATUS_CHOICES = [
        ('received', 'Received'),
        ('reviewed', 'Under Review'),
        ('interview', 'Interview Scheduled'),
        ('offer', 'Offer Extended'),
        ('hired', 'Hired'),
        ('rejected', 'Rejected'),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE,
                            related_name='applications')
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    resume = models.ForeignKey(
        Resume, on_delete=models.SET_NULL, null=True, blank=True
    )
    cover_letter = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=30, choices=STATUS_CHOICES, default='received'
    )

    def __str__(self):
        return f"{self.applicant.username} -> {self.job.title}"
