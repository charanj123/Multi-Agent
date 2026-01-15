from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os

from .models import Project, ProjectPhase
from .serializers import ProjectSerializer, ProjectCreateSerializer
from .document_driven_orchestrator import DocumentDrivenOrchestrator
from memory.document_ingestion import DocumentIngestionEngine


class EnhancedProjectViewSet(viewsets.ModelViewSet):
    """Enhanced project viewset with document management."""
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    parser_classes = (MultiPartParser, FormParser, JSONParser)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ProjectCreateSerializer
        return ProjectSerializer
    
    def create(self, request):
        serializer = ProjectCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Extract document paths if provided
        document_paths = request.data.get('document_paths', [])
        
        orchestrator = DocumentDrivenOrchestrator()
        project = orchestrator.create_project(
            name=serializer.validated_data['name'],
            description=serializer.validated_data['description'],
            requirements=serializer.validated_data['requirements'],
            tech_stack=serializer.validated_data.get('tech_stack'),
            document_paths=document_paths if document_paths else None
        )
        
        return Response(
            ProjectSerializer(project).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['post'], parser_classes=[MultiPartParser, FormParser])
    def upload_documents(self, request, pk=None):
        """Upload documents for a project."""
        project = self.get_object()
        uploaded_files = request.FILES.getlist('documents')
        
        if not uploaded_files:
            return Response(
                {'error': 'No documents provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Save uploaded files
        saved_paths = []
        upload_dir = os.path.join('workspace', f'project_{pk}', 'docs')
        os.makedirs(upload_dir, exist_ok=True)
        
        for uploaded_file in uploaded_files:
            file_path = os.path.join(upload_dir, uploaded_file.name)
            
            # Save file
            with open(file_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            
            saved_paths.append(file_path)
        
        # Ingest documents
        orchestrator = DocumentDrivenOrchestrator()
        result = orchestrator.upload_documents(project.id, saved_paths)
        
        return Response({
            'message': f'Uploaded {len(saved_paths)} documents',
            'ingestion_result': result,
            'files': saved_paths
        })
    
    @action(detail=True, methods=['post'])
    def ingest_directory(self, request, pk=None):
        """Ingest all documents from a directory."""
        project = self.get_object()
        directory_path = request.data.get('directory_path')
        
        if not directory_path or not os.path.isdir(directory_path):
            return Response(
                {'error': 'Invalid directory path'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        orchestrator = DocumentDrivenOrchestrator()
        result = orchestrator.upload_documents(project.id, [directory_path])
        
        return Response(result)
    
    @action(detail=True, methods=['get'])
    def documentation_status(self, request, pk=None):
        """Get documentation status for project."""
        orchestrator = DocumentDrivenOrchestrator()
        status_data = orchestrator.get_project_documentation_status(pk)
        
        return Response(status_data)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start project with document validation."""
        try:
            orchestrator = DocumentDrivenOrchestrator()
            orchestrator.start_project(pk)
            project = Project.objects.get(id=pk)
            return Response(ProjectSerializer(project).data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def toggle_strict_mode(self, request, pk=None):
        """Toggle strict mode for document validation."""
        enable = request.data.get('enable', True)
        
        orchestrator = DocumentDrivenOrchestrator()
        if enable:
            orchestrator.enable_strict_mode()
        else:
            orchestrator.disable_strict_mode()
        
        project = self.get_object()
        project.metadata['strict_mode'] = enable
        project.save()
        
        return Response({
            'strict_mode': enable,
            'message': f'Strict mode {"enabled" if enable else "disabled"}'
        })
    
    @action(detail=True, methods=['get'])
    def query_documents(self, request, pk=None):
        """Query project documents."""
        query = request.query_params.get('query', '')
        doc_types = request.query_params.getlist('types', [])
        top_k = int(request.query_params.get('top_k', 5))
        
        if not query:
            return Response(
                {'error': 'Query parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        doc_engine = DocumentIngestionEngine(pk)
        results = doc_engine.query_documents(
            query=query,
            document_types=doc_types if doc_types else None,
            top_k=top_k
        )
        
        return Response({
            'query': query,
            'results': results,
            'count': len(results)
        })


@api_view(['POST'])
def validate_output(request):
    """Validate agent output against documents."""
    project_id = request.data.get('project_id')
    agent_output = request.data.get('output')
    validation_queries = request.data.get('queries', [])
    
    if not all([project_id, agent_output]):
        return Response(
            {'error': 'project_id and output required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    doc_engine = DocumentIngestionEngine(project_id)
    validation = doc_engine.validate_against_documents(agent_output, validation_queries)
    
    return Response(validation)


@api_view(['GET'])
def document_types(request):
    """Get available document types and their priorities."""
    doc_engine = DocumentIngestionEngine(1)  # Dummy project ID
    
    return Response({
        'types': list(doc_engine.document_priority.keys()),
        'priorities': doc_engine.document_priority,
        'supported_formats': doc_engine.SUPPORTED_FORMATS
    })
