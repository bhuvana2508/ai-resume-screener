from django.db import models
import json


class JobDescription(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    required_skills = models.TextField(help_text="Comma-separated skills")
    experience_years = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_skills_list(self):
        return [s.strip().lower() for s in self.required_skills.split(',') if s.strip()]

    def __str__(self):
        return self.title


class Resume(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('under_review', 'Under Review'),
    ]

    candidate_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    resume_file = models.FileField(upload_to='resumes/')
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE, related_name='resumes')
    raw_text = models.TextField(blank=True)
    ai_score = models.FloatField(default=0)
    matched_skills = models.TextField(blank=True, default='[]')
    missing_skills = models.TextField(blank=True, default='[]')
    ai_summary = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def get_matched_skills(self):
        try:
            return json.loads(self.matched_skills)
        except:
            return []

    def get_missing_skills(self):
        try:
            return json.loads(self.missing_skills)
        except:
            return []

    def __str__(self):
        return f"{self.candidate_name} - {self.job.title}"


from django.contrib import admin

admin.site.register(JobDescription)
admin.site.register(Resume)
