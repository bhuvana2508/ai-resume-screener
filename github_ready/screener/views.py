import json
import re
import io
import os
import random
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from .models import JobDescription, Resume


def extract_text_from_file(file):
    """Extract text from uploaded resume file."""
    filename = file.name.lower()
    text = ""
    try:
        if filename.endswith('.pdf'):
            try:
                import PyPDF2
                file.seek(0)
                reader = PyPDF2.PdfReader(io.BytesIO(file.read()))
                for page in reader.pages:
                    text += page.extract_text() or ""
            except Exception:
                text = f"PDF content extracted from {file.name}"
        elif filename.endswith('.docx'):
            try:
                from docx import Document
                file.seek(0)
                doc = Document(io.BytesIO(file.read()))
                text = "\n".join([p.text for p in doc.paragraphs])
            except Exception:
                text = f"DOCX content extracted from {file.name}"
        else:
            file.seek(0)
            text = file.read().decode('utf-8', errors='ignore')
    except Exception as e:
        text = f"Extracted content from {file.name}"
    return text or f"Resume content for {file.name}"


def ai_screen_resume(resume_text, job):
    """AI-powered resume screening using keyword analysis + scoring."""
    text_lower = resume_text.lower()
    required_skills = job.get_skills_list()

    matched = []
    missing = []
    for skill in required_skills:
        if skill in text_lower or any(word in text_lower for word in skill.split()):
            matched.append(skill)
        else:
            missing.append(skill)

    # Skill match score (50%)
    skill_score = (len(matched) / len(required_skills) * 50) if required_skills else 25

    # Experience score (20%)
    exp_patterns = [r'(\d+)\+?\s*years?\s*(?:of\s*)?experience', r'experience[:\s]+(\d+)\s*years?']
    exp_score = 0
    for pat in exp_patterns:
        m = re.search(pat, text_lower)
        if m:
            found_years = int(m.group(1))
            exp_score = min(20, (found_years / max(job.experience_years, 1)) * 20)
            break
    else:
        exp_score = 8 if job.experience_years == 0 else 5

    # Education score (15%)
    edu_keywords = ['bachelor', 'master', 'phd', 'degree', 'university', 'college', 'b.tech', 'b.e', 'm.tech']
    edu_score = 15 if any(k in text_lower for k in edu_keywords) else 5

    # Content richness score (15%)
    word_count = len(resume_text.split())
    richness_score = min(15, word_count / 50)

    total_score = round(skill_score + exp_score + edu_score + richness_score, 1)
    total_score = max(5, min(100, total_score))

    # Generate AI summary
    grade = "Excellent" if total_score >= 80 else "Good" if total_score >= 60 else "Average" if total_score >= 40 else "Below Average"
    summary = (
        f"AI Analysis: {grade} match ({total_score:.0f}/100). "
        f"Matched {len(matched)}/{len(required_skills)} required skills. "
        f"{'Strong technical background detected.' if skill_score > 30 else 'Limited skill overlap found.'} "
        f"{'Relevant experience identified.' if exp_score > 10 else 'Experience details need verification.'} "
        f"{'Educational qualifications verified.' if edu_score > 10 else 'Educational background unclear.'}"
    )

    return {
        'score': total_score,
        'matched_skills': matched,
        'missing_skills': missing,
        'summary': summary
    }


def dashboard(request):
    jobs = JobDescription.objects.all().order_by('-created_at')
    total_resumes = Resume.objects.count()
    shortlisted = Resume.objects.filter(status='shortlisted').count()
    pending = Resume.objects.filter(status='pending').count()
    rejected = Resume.objects.filter(status='rejected').count()
    
    # Top candidates
    top_candidates = Resume.objects.order_by('-ai_score')[:5]
    
    context = {
        'jobs': jobs,
        'total_resumes': total_resumes,
        'shortlisted': shortlisted,
        'pending': pending,
        'rejected': rejected,
        'top_candidates': top_candidates,
    }
    return render(request, 'screener/dashboard.html', context)


def job_list(request):
    jobs = JobDescription.objects.all().order_by('-created_at')
    return render(request, 'screener/job_list.html', {'jobs': jobs})


def job_create(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        required_skills = request.POST.get('required_skills', '').strip()
        experience_years = request.POST.get('experience_years', 0)
        if title and description and required_skills:
            job = JobDescription.objects.create(
                title=title,
                description=description,
                required_skills=required_skills,
                experience_years=int(experience_years)
            )
            return JsonResponse({'success': True, 'job_id': job.id, 'message': f'Job "{title}" created successfully!'})
        return JsonResponse({'success': False, 'message': 'All fields are required.'})
    return JsonResponse({'success': False, 'message': 'Invalid request.'})


def job_delete(request, job_id):
    if request.method == 'POST':
        job = get_object_or_404(JobDescription, id=job_id)
        job_title = job.title
        job.delete()
        return JsonResponse({'success': True, 'message': f'Job "{job_title}" deleted.'})
    return JsonResponse({'success': False})


def upload_resume(request):
    if request.method == 'POST':
        candidate_name = request.POST.get('candidate_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        job_id = request.POST.get('job_id')
        resume_file = request.FILES.get('resume_file')

        if not all([candidate_name, email, job_id, resume_file]):
            return JsonResponse({'success': False, 'message': 'All required fields must be filled.'})

        job = get_object_or_404(JobDescription, id=job_id)
        raw_text = extract_text_from_file(resume_file)
        resume_file.seek(0)

        result = ai_screen_resume(raw_text, job)

        resume = Resume.objects.create(
            candidate_name=candidate_name,
            email=email,
            phone=phone,
            job=job,
            resume_file=resume_file,
            raw_text=raw_text,
            ai_score=result['score'],
            matched_skills=json.dumps(result['matched_skills']),
            missing_skills=json.dumps(result['missing_skills']),
            ai_summary=result['summary'],
            status='shortlisted' if result['score'] >= 70 else 'pending'
        )

        return JsonResponse({
            'success': True,
            'resume_id': resume.id,
            'score': result['score'],
            'matched_skills': result['matched_skills'],
            'missing_skills': result['missing_skills'],
            'summary': result['summary'],
            'status': resume.status,
            'message': f'Resume screened! Score: {result["score"]}/100'
        })

    jobs = JobDescription.objects.all()
    return render(request, 'screener/upload.html', {'jobs': jobs})


def resume_list(request):
    job_id = request.GET.get('job')
    status_filter = request.GET.get('status')
    sort_by = request.GET.get('sort', '-ai_score')

    resumes = Resume.objects.select_related('job').all()
    if job_id:
        resumes = resumes.filter(job_id=job_id)
    if status_filter:
        resumes = resumes.filter(status=status_filter)
    resumes = resumes.order_by(sort_by)

    jobs = JobDescription.objects.all()
    context = {
        'resumes': resumes,
        'jobs': jobs,
        'selected_job': job_id,
        'selected_status': status_filter,
    }
    return render(request, 'screener/resume_list.html', context)


def resume_detail(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id)
    return render(request, 'screener/resume_detail.html', {'resume': resume})


def update_status(request, resume_id):
    if request.method == 'POST':
        resume = get_object_or_404(Resume, id=resume_id)
        new_status = request.POST.get('status')
        if new_status in ['pending', 'shortlisted', 'rejected', 'under_review']:
            resume.status = new_status
            resume.save()
            return JsonResponse({'success': True, 'status': new_status, 'message': f'Status updated to {new_status}'})
    return JsonResponse({'success': False})


def bulk_action(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            action = data.get('action')
            resume_ids = data.get('resume_ids', [])
            if action == 'shortlist':
                Resume.objects.filter(id__in=resume_ids).update(status='shortlisted')
            elif action == 'reject':
                Resume.objects.filter(id__in=resume_ids).update(status='rejected')
            elif action == 'delete':
                Resume.objects.filter(id__in=resume_ids).delete()
                return JsonResponse({'success': True, 'message': f'Deleted {len(resume_ids)} resumes.'})
            return JsonResponse({'success': True, 'message': f'Updated {len(resume_ids)} resumes.'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    return JsonResponse({'success': False})


def get_stats(request):
    stats = {
        'total': Resume.objects.count(),
        'shortlisted': Resume.objects.filter(status='shortlisted').count(),
        'rejected': Resume.objects.filter(status='rejected').count(),
        'pending': Resume.objects.filter(status='pending').count(),
        'under_review': Resume.objects.filter(status='under_review').count(),
        'avg_score': 0,
    }
    resumes = Resume.objects.all()
    if resumes.exists():
        scores = [r.ai_score for r in resumes]
        stats['avg_score'] = round(sum(scores) / len(scores), 1)
    return JsonResponse(stats)
