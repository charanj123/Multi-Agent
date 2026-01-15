from rest_framework import serializers
from .models import Agent, AgentExecution, AgentModel


class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agent
        fields = '__all__'


class AgentExecutionSerializer(serializers.ModelSerializer):
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    agent_type = serializers.CharField(source='agent.agent_type', read_only=True)
    
    class Meta:
        model = AgentExecution
        fields = '__all__'


class AgentModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentModel
        fields = '__all__'
