from django.contrib import admin
from .models import Agent, AgentExecution, AgentModel


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['name', 'agent_type', 'status', 'model_name', 'updated_at']
    list_filter = ['agent_type', 'status']
    search_fields = ['name', 'description']


@admin.register(AgentExecution)
class AgentExecutionAdmin(admin.ModelAdmin):
    list_display = ['agent', 'task_id', 'project_id', 'status', 'started_at', 'completed_at']
    list_filter = ['status', 'agent__agent_type']
    search_fields = ['task_id', 'project_id']


@admin.register(AgentModel)
class AgentModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'model_id', 'model_type', 'provider', 'is_active']
    list_filter = ['model_type', 'provider', 'is_active']
