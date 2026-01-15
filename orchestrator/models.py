from django.db import models
from django.contrib.postgres.fields import JSONField


class Project(models.Model):
    STATUS_CHOICES = [
        ('initialized', 'Initialized'),
        ('planning', 'Planning'),
        ('in_progress', 'In Progress'),
        ('testing', 'Testing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('paused', 'Paused'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.JSONField()
    tech_stack = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='initialized')
    current_phase = models.CharField(max_length=50, blank=True)
    workspace_path = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'projects'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.status})"


class ProjectPhase(models.Model):
    PHASE_TYPES = [
        ('research', 'Research'),
        ('system_design', 'System Design'),
        ('database_design', 'Database Design'),
        ('api_design', 'API Design'),
        ('backend_dev', 'Backend Development'),
        ('frontend_dev', 'Frontend Development'),
        ('integration', 'Integration'),
        ('testing', 'Testing'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('blocked', 'Blocked'),
    ]
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='phases')
    phase_type = models.CharField(max_length=50, choices=PHASE_TYPES)
    assigned_agent_type = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    order = models.IntegerField()
    dependencies = models.JSONField(default=list)
    input_data = models.JSONField(default=dict)
    output_data = models.JSONField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    class Meta:
        db_table = 'project_phases'
        ordering = ['project', 'order']
        unique_together = ['project', 'phase_type']
    
    def __str__(self):
        return f"{self.project.name} - {self.phase_type} ({self.status})"


class TaskQueue(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('queued', 'Queued'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('retrying', 'Retrying'),
    ]
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    phase = models.ForeignKey(ProjectPhase, on_delete=models.CASCADE, related_name='tasks', null=True)
    task_type = models.CharField(max_length=50)
    agent_type = models.CharField(max_length=50)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='queued')
    task_data = models.JSONField()
    result_data = models.JSONField(null=True, blank=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    assigned_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_log = models.TextField(blank=True)
    
    class Meta:
        db_table = 'task_queue'
        ordering = ['-priority', 'created_at']
        indexes = [
            models.Index(fields=['status', 'agent_type']),
            models.Index(fields=['project', 'status']),
        ]
    
    def __str__(self):
        return f"{self.task_type} for {self.project.name} ({self.status})"


class AgentCommunication(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='communications')
    from_agent = models.CharField(max_length=50)
    to_agent = models.CharField(max_length=50)
    message_type = models.CharField(max_length=50)
    content = models.JSONField()
    timestamp = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'agent_communications'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.from_agent} -> {self.to_agent} ({self.message_type})"
