from django.db import models
from django.contrib.postgres.fields import JSONField


class Agent(models.Model):
    AGENT_TYPES = [
        ('orchestrator', 'Orchestrator'),
        ('system_design', 'System Design Agent'),
        ('db_architect', 'Database & Architecture Agent'),
        ('api_designer', 'API Designer Agent'),
        ('research', 'Research Agent'),
        ('backend_dev', 'Backend Developer Agent'),
        ('frontend_dev', 'Frontend Developer Agent'),
        ('integrator', 'Frontend-Backend Integrator Agent'),
        ('tester', 'QA & Testing Agent'),
    ]
    
    STATUS_CHOICES = [
        ('idle', 'Idle'),
        ('working', 'Working'),
        ('waiting', 'Waiting'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    agent_type = models.CharField(max_length=50, choices=AGENT_TYPES, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    model_name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='idle')
    current_task_id = models.CharField(max_length=100, blank=True, null=True)
    capabilities = models.JSONField(default=list)
    config = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'agents'
        ordering = ['agent_type']
    
    def __str__(self):
        return f"{self.name} ({self.agent_type})"


class AgentExecution(models.Model):
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='executions')
    task_id = models.CharField(max_length=100, db_index=True)
    project_id = models.CharField(max_length=100, db_index=True)
    input_data = models.JSONField()
    output_data = models.JSONField(null=True, blank=True)
    status = models.CharField(max_length=20, default='pending')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, null=True)
    execution_logs = models.TextField(blank=True)
    metadata = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'agent_executions'
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['task_id', 'status']),
            models.Index(fields=['project_id', 'agent']),
        ]
    
    def __str__(self):
        return f"{self.agent.name} - {self.task_id} ({self.status})"


class AgentModel(models.Model):
    name = models.CharField(max_length=200, unique=True)
    model_id = models.CharField(max_length=500)
    model_type = models.CharField(max_length=50)
    provider = models.CharField(max_length=50, default='huggingface')
    parameters = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    performance_metrics = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'agent_models'
    
    def __str__(self):
        return f"{self.name} ({self.model_id})"
