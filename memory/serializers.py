from rest_framework import serializers
from .models import ProjectMemory, AgentMemory, DocumentStore


class ProjectMemorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectMemory
        fields = '__all__'


class AgentMemorySerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentMemory
        fields = '__all__'


class DocumentStoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentStore
        fields = '__all__'
