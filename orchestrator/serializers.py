from rest_framework import serializers
from .models import Project, ProjectPhase, TaskQueue, AgentCommunication


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = '__all__'


class ProjectPhaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPhase
        fields = '__all__'


class TaskQueueSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskQueue
        fields = '__all__'


class AgentCommunicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentCommunication
        fields = '__all__'


class ProjectCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    description = serializers.CharField()
    requirements = serializers.JSONField()
    tech_stack = serializers.JSONField(required=False)
