from django.urls import path
from . import views

urlpatterns = [
    path('queue/process/', views.trigger_queue_processing, name='process-queue'),
    path('report/<int:project_id>/', views.get_project_report, name='project-report'),
]
