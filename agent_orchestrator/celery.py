import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agent_orchestrator.settings')

app = Celery('agent_orchestrator')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
