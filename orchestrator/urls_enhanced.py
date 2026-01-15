from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views_enhanced import EnhancedProjectViewSet, validate_output, document_types
from .views import ProjectPhaseViewSet, TaskQueueViewSet, orchestrator_status

router = DefaultRouter()
router.register(r'projects', EnhancedProjectViewSet, basename='project')
router.register(r'phases', ProjectPhaseViewSet, basename='phase')
router.register(r'tasks', TaskQueueViewSet, basename='task')

urlpatterns = [
    path('', include(router.urls)),
    path('status/', orchestrator_status, name='orchestrator-status'),
    path('validate-output/', validate_output, name='validate-output'),
    path('document-types/', document_types, name='document-types'),
]
