from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Agent, AgentExecution, AgentModel
from .serializers import AgentSerializer, AgentExecutionSerializer, AgentModelSerializer


class AgentViewSet(viewsets.ModelViewSet):
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer
    
    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        agent = self.get_object()
        task_data = request.data
        
        return Response({
            'message': f'Task submitted to {agent.name}',
            'agent_id': agent.id,
            'status': 'queued'
        })
    
    @action(detail=False, methods=['get'])
    def status_overview(self, request):
        agents = Agent.objects.all()
        overview = []
        for agent in agents:
            overview.append({
                'id': agent.id,
                'name': agent.name,
                'type': agent.agent_type,
                'status': agent.status,
                'current_task': agent.current_task_id
            })
        return Response(overview)


class AgentExecutionViewSet(viewsets.ModelViewSet):
    queryset = AgentExecution.objects.all()
    serializer_class = AgentExecutionSerializer
    
    def get_queryset(self):
        queryset = AgentExecution.objects.all()
        project_id = self.request.query_params.get('project_id')
        agent_type = self.request.query_params.get('agent_type')
        
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        if agent_type:
            queryset = queryset.filter(agent__agent_type=agent_type)
            
        return queryset


class AgentModelViewSet(viewsets.ModelViewSet):
    queryset = AgentModel.objects.all()
    serializer_class = AgentModelSerializer
