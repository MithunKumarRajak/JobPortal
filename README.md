# JobPortal 🚀

A professional, full-featured job board platform built with Django. Connects job seekers with employers through a modern, responsive interface.

## ✨ Key Features

### 👨‍💼 For Job Seekers
*   **Advanced Job Search**: Filter by location, type, and keywords.
*   **Profile Management**: Showcase skills, experience, and social links.
*   **Application Tracking**: Real-time status updates (Received → Interview → Offer).
*   **One-Click Apply**: Easy application process with resume uploads.

### 🏢 For Employers
*   **Company Dashboard**: Manage job postings and company profile.
*   **Application Management**: Review candidates with a professional workflow.
*   **Quick Actions**: Schedule interviews or extend offers with one click.
*   **Analytics**: Track views and application stats.

## 🛠️ Tech Stack
*   **Backend**: Django 5.2, Python 3.13
*   **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
*   **Database**: SQLite (Dev) / PostgreSQL (Prod ready)

## 🚀 Quick Start

1.  **Clone & Install**
    ```bash
    git clone <repository-url>
    cd JobPortal
    pip install -r requirements.txt
    ```

2.  **Setup Database**
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

3.  **Create Test Data (Optional)**
    ```bash
    python manage.py create_job_fixtures  # Generates 21 sample jobs
    python manage.py createsuperuser      # Create admin account
    ```

4.  **Run Server**
    ```bash
    python manage.py runserver
    ```
    Visit: `http://127.0.0.1:8000`

## 🧪 Running Tests
```bash
python manage.py test jobs
```

## 📄 License
MIT License. Built for educational and portfolio purposes.
