from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from .models import Project, ProjectPhase, TaskQueue, AgentCommunication
from .serializers import (
    ProjectSerializer, ProjectPhaseSerializer, TaskQueueSerializer,
    AgentCommunicationSerializer, ProjectCreateSerializer
)
from .orchestrator_engine import OrchestratorEngine


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ProjectCreateSerializer
        return ProjectSerializer
    
    def create(self, request):
        serializer = ProjectCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        orchestrator = OrchestratorEngine()
        project = orchestrator.create_project(
            name=serializer.validated_data['name'],
            description=serializer.validated_data['description'],
            requirements=serializer.validated_data['requirements'],
            tech_stack=serializer.validated_data.get('tech_stack')
        )
        
        return Response(
            ProjectSerializer(project).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        orchestrator = OrchestratorEngine()
        orchestrator.start_project(pk)
        project = Project.objects.get(id=pk)
        return Response(ProjectSerializer(project).data)
    
    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        orchestrator = OrchestratorEngine()
        orchestrator.pause_project(pk)
        project = Project.objects.get(id=pk)
        return Response(ProjectSerializer(project).data)
    
    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        orchestrator = OrchestratorEngine()
        orchestrator.resume_project(pk)
        project = Project.objects.get(id=pk)
        return Response(ProjectSerializer(project).data)
    
    @action(detail=True, methods=['get'])
    def detailed_status(self, request, pk=None):
        orchestrator = OrchestratorEngine()
        status_data = orchestrator.get_project_status(pk)
        return Response(status_data)


class ProjectPhaseViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ProjectPhase.objects.all()
    serializer_class = ProjectPhaseSerializer
    
    def get_queryset(self):
        queryset = ProjectPhase.objects.all()
        project_id = self.request.query_params.get('project_id')
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        return queryset


class TaskQueueViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TaskQueue.objects.all()
    serializer_class = TaskQueueSerializer
    
    def get_queryset(self):
        queryset = TaskQueue.objects.all()
        project_id = self.request.query_params.get('project_id')
        status_filter = self.request.query_params.get('status')
        
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
            
        return queryset


@api_view(['GET'])
def orchestrator_status(request):
    from agents.models import Agent
    
    agents = Agent.objects.all()
    active_projects = Project.objects.filter(status='in_progress').count()
    queued_tasks = TaskQueue.objects.filter(status='queued').count()
    
    return Response({
        'agents': [
            {
                'type': agent.agent_type,
                'status': agent.status,
                'current_task': agent.current_task_id
            }
            for agent in agents
        ],
        'active_projects': active_projects,
        'queued_tasks': queued_tasks
    })
