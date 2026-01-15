from django.db import models


class ProjectMemory(models.Model):
    project_id = models.IntegerField(db_index=True)
    phase = models.CharField(max_length=50, db_index=True)
    content_type = models.CharField(max_length=50)
    content = models.TextField()
    metadata = models.JSONField(default=dict)
    vector_id = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'project_memory'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['project_id', 'phase']),
        ]
    
    def __str__(self):
        return f"Memory for project {self.project_id} - {self.phase}"


class AgentMemory(models.Model):
    agent_type = models.CharField(max_length=50, db_index=True)
    memory_type = models.CharField(max_length=50)
    content = models.TextField()
    metadata = models.JSONField(default=dict)
    vector_id = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'agent_memory'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.agent_type} - {self.memory_type}"


class DocumentStore(models.Model):
    project_id = models.IntegerField(db_index=True)
    document_type = models.CharField(max_length=50)
    title = models.CharField(max_length=500)
    content = models.TextField()
    file_path = models.CharField(max_length=1000, blank=True)
    metadata = models.JSONField(default=dict)
    vector_ids = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'document_store'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.document_type})"
