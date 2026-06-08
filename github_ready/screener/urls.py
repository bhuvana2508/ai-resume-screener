from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/create/', views.job_create, name='job_create'),
    path('jobs/<int:job_id>/delete/', views.job_delete, name='job_delete'),
    path('upload/', views.upload_resume, name='upload_resume'),
    path('resumes/', views.resume_list, name='resume_list'),
    path('resumes/<int:resume_id>/', views.resume_detail, name='resume_detail'),
    path('resumes/<int:resume_id>/status/', views.update_status, name='update_status'),
    path('resumes/bulk/', views.bulk_action, name='bulk_action'),
    path('api/stats/', views.get_stats, name='get_stats'),
]
