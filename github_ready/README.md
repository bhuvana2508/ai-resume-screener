# AI Resume Screening Tool

A full-stack web application built with **Python** and **Django** that uses AI-powered analysis to automatically screen and score resumes against job descriptions.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Django](https://img.shields.io/badge/Django-4.2-green?logo=django)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey?logo=sqlite)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Features

- **AI Resume Scoring** — Automatically scores each resume (0–100) based on skill match, experience, education, and content richness
- **Job Description Management** — Create and manage job postings with required skills and experience requirements
- **Resume Upload & Parsing** — Supports PDF and DOCX resume uploads with automatic text extraction (PyPDF2 / python-docx)
- **Skill Gap Analysis** — Identifies matched and missing skills for each candidate
- **Candidate Dashboard** — View top candidates, score distributions, and hiring pipeline stats
- **Status Workflow** — Move candidates through Pending → Under Review → Shortlisted / Rejected
- **Bulk Actions** — Shortlist, reject, or delete multiple resumes at once
- **Responsive UI** — Clean Bootstrap-based interface for HR and candidate views

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Django 4.2 |
| Database | SQLite (dev) / PostgreSQL (prod) |
| PDF Parsing | PyPDF2 |
| DOCX Parsing | python-docx |
| Frontend | HTML5, Bootstrap, JavaScript |
| Auth | Django built-in auth |

---

## Project Structure

```
resume_screener/
├── manage.py
├── requirements.txt
├── .env.example
├── resume_screener/          # Project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── screener/                 # Main app
    ├── models.py             # JobDescription, Resume models
    ├── views.py              # All view logic + AI scoring
    ├── urls.py               # App URL routes
    ├── admin.py              # Admin registration
    ├── migrations/
    └── templates/screener/
        ├── base.html
        ├── dashboard.html
        ├── job_list.html
        ├── upload.html
        ├── resume_list.html
        └── resume_detail.html
```

---

## Getting Started

### Prerequisites
- Python 3.10 or higher
- pip

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/ai-resume-screener.git
   cd ai-resume-screener
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and set your SECRET_KEY
   ```

5. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser (for admin panel)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start the development server**
   ```bash
   python manage.py runserver
   ```

8. **Open your browser** at `http://127.0.0.1:8000`

---

## How It Works

### AI Scoring Algorithm

Each uploaded resume is scored out of 100 using four weighted criteria:

| Criteria | Weight | Description |
|---|---|---|
| Skill Match | 50% | % of required skills found in resume text |
| Experience | 20% | Years of experience vs. job requirement |
| Education | 15% | Presence of degree/qualification keywords |
| Content Richness | 15% | Resume word count and detail level |

Candidates scoring **70+** are automatically moved to **Shortlisted** status.

### Key API Endpoints

| Method | URL | Description |
|---|---|---|
| GET | `/` | Dashboard with pipeline stats |
| GET/POST | `/jobs/` | List and create job descriptions |
| GET/POST | `/upload/` | Upload and screen a resume |
| GET | `/resumes/` | View all screened resumes |
| GET | `/resumes/<id>/` | Candidate detail view |
| POST | `/resumes/<id>/status/` | Update candidate status |
| POST | `/resumes/bulk/` | Bulk shortlist/reject/delete |
| GET | `/api/stats/` | Live pipeline statistics (JSON) |

---

## Screenshots

> *Add screenshots of your dashboard, resume upload, and candidate detail pages here*

---

## Future Enhancements

- [ ] Integrate Google Gemini API for deeper semantic resume analysis
- [ ] JWT authentication for HR and Candidate role-based access (RBAC)
- [ ] PostgreSQL production database configuration
- [ ] REST API with Django REST Framework (DRF)
- [ ] Email notifications for shortlisted candidates
- [ ] Docker containerisation
- [ ] Deploy to Railway / Render

---

## Author

**Bhuvaneswari B**  
Python Full Stack Developer | Power Platform Developer  
[LinkedIn](https://linkedin.com/in/bhuvana-bhuvanesh-baa851247) · Chennai, Tamil Nadu

---

## License

This project is open source and available under the [MIT License](LICENSE).
