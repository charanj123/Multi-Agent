from django.contrib import admin
from .models import Project, ProjectPhase, TaskQueue, AgentCommunication


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'current_phase', 'created_at', 'updated_at']
    list_filter = ['status']
    search_fields = ['name', 'description']


@admin.register(ProjectPhase)
class ProjectPhaseAdmin(admin.ModelAdmin):
    list_display = ['project', 'phase_type', 'assigned_agent_type', 'status', 'order']
    list_filter = ['phase_type', 'status']
    search_fields = ['project__name']


@admin.register(TaskQueue)
class TaskQueueAdmin(admin.ModelAdmin):
    list_display = ['project', 'task_type', 'agent_type', 'priority', 'status', 'created_at']
    list_filter = ['status', 'priority', 'agent_type']
    search_fields = ['project__name', 'task_type']


@admin.register(AgentCommunication)
class AgentCommunicationAdmin(admin.ModelAdmin):
    list_display = ['from_agent', 'to_agent', 'message_type', 'timestamp', 'read']
    list_filter = ['message_type', 'read']
