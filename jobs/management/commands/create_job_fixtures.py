from django.core.management.base import BaseCommand
from jobs.models import Job, Company
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Creates 3 job postings for each job type'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating test data...')

        # Ensure a user exists
        user, created = User.objects.get_or_create(
            username='fixture_user',
            defaults={'email': 'fixture@example.com'}
        )
        if created:
            user.set_password('password123')
            user.save()
            self.stdout.write('Created test user: fixture_user')

        # Ensure a company exists
        company, created = Company.objects.get_or_create(
            name='Fixture Company',
            defaults={
                'owner': user,
                'description': 'A company for testing purposes.',
                'website': 'https://example.com'
            }
        )
        if created:
            self.stdout.write('Created test company: Fixture Company')

        # Create jobs
        job_types = Job.JOB_TYPE_CHOICES
        created_count = 0

        for code, label in job_types:
            for i in range(1, 4): # Create 3 of each
                title = f'{label} Developer {i}'
                # We use get_or_create to avoid duplicates if run multiple times
                # However, slug uniqueness might be an issue if titles are same.
                # The model handles slug generation on save if not provided.
                
                # Check if it exists by title and company to avoid creating duplicates
                if not Job.objects.filter(title=title, company=company).exists():
                    Job.objects.create(
                        title=title,
                        company=company,
                        description=f'This is a description for {title}. We are looking for a {label} developer.',
                        location='Remote',
                        job_type=code,
                        salary_min=50000,
                        salary_max=80000,
                        vacancy=1
                    )
                    created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully created {created_count} new jobs.'))
        
        # Verification
        self.stdout.write('--- Verification ---')
        total_jobs = Job.objects.count()
        self.stdout.write(f'Total jobs in database: {total_jobs}')
        
        for code, label in job_types:
            count = Job.objects.filter(job_type=code).count()
            self.stdout.write(f'{label} ({code}): {count}')
            if count < 3:
                 self.stdout.write(self.style.WARNING(f'Warning: Only {count} jobs for {label}'))
