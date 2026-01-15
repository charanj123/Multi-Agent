from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AgentViewSet, AgentExecutionViewSet, AgentModelViewSet

router = DefaultRouter()
router.register(r'', AgentViewSet, basename='agent')
router.register(r'executions', AgentExecutionViewSet, basename='execution')
router.register(r'models', AgentModelViewSet, basename='model')

urlpatterns = [
    path('', include(router.urls)),
]
