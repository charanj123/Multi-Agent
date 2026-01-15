from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('orchestrator.urls')),
    path('api/agents/', include('agents.urls')),
    path('api/tasks/', include('tasks.urls')),
    path('api/memory/', include('memory.urls')),
]
