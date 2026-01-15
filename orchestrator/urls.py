from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, ProjectPhaseViewSet, TaskQueueViewSet, orchestrator_status

router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'phases', ProjectPhaseViewSet, basename='phase')
router.register(r'tasks', TaskQueueViewSet, basename='task')

urlpatterns = [
    path('', include(router.urls)),
    path('status/', orchestrator_status, name='orchestrator-status'),
]
