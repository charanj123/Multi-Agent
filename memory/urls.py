from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProjectMemoryViewSet, AgentMemoryViewSet, DocumentStoreViewSet,
    query_memory, query_documents
)

router = DefaultRouter()
router.register(r'project', ProjectMemoryViewSet, basename='project-memory')
router.register(r'agent', AgentMemoryViewSet, basename='agent-memory')
router.register(r'documents', DocumentStoreViewSet, basename='documents')

urlpatterns = [
    path('', include(router.urls)),
    path('query/', query_memory, name='query-memory'),
    path('query-documents/', query_documents, name='query-documents'),
]
