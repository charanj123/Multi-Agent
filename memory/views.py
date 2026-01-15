from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from .models import ProjectMemory, AgentMemory, DocumentStore
from .serializers import ProjectMemorySerializer, AgentMemorySerializer, DocumentStoreSerializer
from .vector_store import VectorMemoryStore


class ProjectMemoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ProjectMemory.objects.all()
    serializer_class = ProjectMemorySerializer
    
    def get_queryset(self):
        queryset = ProjectMemory.objects.all()
        project_id = self.request.query_params.get('project_id')
        phase = self.request.query_params.get('phase')
        
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        if phase:
            queryset = queryset.filter(phase=phase)
            
        return queryset


class AgentMemoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AgentMemory.objects.all()
    serializer_class = AgentMemorySerializer
    
    def get_queryset(self):
        queryset = AgentMemory.objects.all()
        agent_type = self.request.query_params.get('agent_type')
        
        if agent_type:
            queryset = queryset.filter(agent_type=agent_type)
            
        return queryset


class DocumentStoreViewSet(viewsets.ModelViewSet):
    queryset = DocumentStore.objects.all()
    serializer_class = DocumentStoreSerializer
    
    def get_queryset(self):
        queryset = DocumentStore.objects.all()
        project_id = self.request.query_params.get('project_id')
        
        if project_id:
            queryset = queryset.filter(project_id=project_id)
            
        return queryset


@api_view(['POST'])
def query_memory(request):
    project_id = request.data.get('project_id')
    query = request.data.get('query')
    top_k = request.data.get('top_k', 5)
    
    if not project_id or not query:
        return Response(
            {'error': 'project_id and query are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    vector_store = VectorMemoryStore()
    results = vector_store.query_project_memory(project_id, query, top_k)
    
    return Response({'results': results})


@api_view(['POST'])
def query_documents(request):
    project_id = request.data.get('project_id')
    query = request.data.get('query')
    top_k = request.data.get('top_k', 5)
    
    if not project_id or not query:
        return Response(
            {'error': 'project_id and query are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    vector_store = VectorMemoryStore()
    results = vector_store.query_documents(project_id, query, top_k)
    
    return Response({'results': results})
