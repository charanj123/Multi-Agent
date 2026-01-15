from django.contrib import admin
from .models import ProjectMemory, AgentMemory, DocumentStore


@admin.register(ProjectMemory)
class ProjectMemoryAdmin(admin.ModelAdmin):
    list_display = ['project_id', 'phase', 'content_type', 'created_at']
    list_filter = ['phase', 'content_type']
    search_fields = ['content']


@admin.register(AgentMemory)
class AgentMemoryAdmin(admin.ModelAdmin):
    list_display = ['agent_type', 'memory_type', 'created_at']
    list_filter = ['agent_type', 'memory_type']


@admin.register(DocumentStore)
class DocumentStoreAdmin(admin.ModelAdmin):
    list_display = ['project_id', 'title', 'document_type', 'created_at']
    list_filter = ['document_type']
    search_fields = ['title', 'content']
