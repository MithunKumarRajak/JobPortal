from django.test import TestCase
from django.core.management import call_command
from jobs.models import Job, Company
from django.contrib.auth import get_user_model

User = get_user_model()

class JobFixtureTest(TestCase):
    def test_create_job_fixtures_command(self):
        # Run the management command
        call_command('create_job_fixtures')

        # Verify total number of jobs
        # 7 types * 3 jobs each = 21 jobs
        self.assertEqual(Job.objects.count(), 21)

        # Verify 3 jobs for each type
        job_types = Job.JOB_TYPE_CHOICES
        for code, label in job_types:
            count = Job.objects.filter(job_type=code).count()
            self.assertEqual(count, 3, f"Expected 3 jobs for {label}, found {count}")

        # Verify company and user creation
        self.assertTrue(Company.objects.filter(name='Fixture Company').exists())
        self.assertTrue(User.objects.filter(username='fixture_user').exists())

        # Verify job details for a sample
        sample_job = Job.objects.filter(title='Full-time Developer 1').first()
        self.assertIsNotNone(sample_job)
        self.assertEqual(sample_job.job_type, 'FT')
        self.assertEqual(sample_job.company.name, 'Fixture Company')
