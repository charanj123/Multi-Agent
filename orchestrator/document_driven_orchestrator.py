from typing import Dict, Any, List, Optional
from datetime import datetime
from django.utils import timezone
from .models import Project, ProjectPhase
from .orchestrator_engine import OrchestratorEngine
from memory.document_ingestion import DocumentIngestionEngine
from agents.document_grounded_agent import DocumentGroundedAgent


class DocumentDrivenOrchestrator(OrchestratorEngine):
    """
    Enhanced orchestrator that enforces document-driven development.
    All agent executions are grounded in uploaded documentation.
    """
    
    def __init__(self):
        super().__init__()
        self.document_validation_enabled = True
        self.strict_mode = True
        self.validation_gates = {
            'system_design': ['architecture', 'requirements'],
            'database_design': ['architecture', 'requirements', 'api_reference'],
            'api_design': ['requirements', 'specification'],
            'backend_dev': ['api_reference', 'architecture', 'code_example'],
            'frontend_dev': ['api_reference', 'design'],
            'integration': ['api_reference', 'specification'],
            'testing': ['requirements', 'specification']
        }
    
    def create_project(self, name: str, description: str, requirements: Dict[str, Any],
                      tech_stack: Optional[Dict[str, Any]] = None,
                      document_paths: Optional[List[str]] = None) -> Project:
        """
        Create project with optional document ingestion.
        
        Args:
            name: Project name
            description: Project description
            requirements: Requirements dict
            tech_stack: Technology stack
            document_paths: List of paths to documents to ingest
            
        Returns:
            Created project instance
        """
        # Create base project
        project = super().create_project(name, description, requirements, tech_stack)
        
        # Ingest documents if provided
        if document_paths:
            result = self._ingest_project_documents(project.id, document_paths)
            project.metadata['document_ingestion'] = result
            project.save()
        
        return project
    
    def _ingest_project_documents(self, project_id: int, 
                                  document_paths: List[str]) -> Dict[str, Any]:
        """
        Ingest all provided documents for a project.
        """
        doc_engine = DocumentIngestionEngine(project_id)
        
        results = {
            'total': 0,
            'successful': 0,
            'failed': 0,
            'details': []
        }
        
        for path in document_paths:
            import os
            if os.path.isdir(path):
                # Ingest directory
                result = doc_engine.ingest_directory(path, recursive=True)
                results['total'] += result['total']
                results['successful'] += result['successful']
                results['failed'] += result['failed']
                results['details'].extend(result['details'])
            elif os.path.isfile(path):
                # Ingest single file
                result = doc_engine.ingest_document(path)
                results['total'] += 1
                if result.get('success'):
                    results['successful'] += 1
                else:
                    results['failed'] += 1
                results['details'].append({'file': path, 'result': result})
        
        return results
    
    def start_project(self, project_id: int):
        """
        Start project with document validation.
        """
        project = Project.objects.get(id=project_id)
        
        # Check if documents are available
        doc_engine = DocumentIngestionEngine(project_id)
        
        # Validate that we have necessary documentation
        if self.strict_mode:
            validation = self._validate_project_documentation(project_id)
            
            if not validation['sufficient']:
                project.status = 'blocked'
                project.metadata['blocking_reason'] = 'Insufficient documentation'
                project.metadata['missing_docs'] = validation['missing']
                project.save()
                
                raise ValueError(
                    f"Cannot start project: {validation['message']}\n"
                    f"Missing: {', '.join(validation['missing'])}"
                )
        
        # Update all agents to use document grounding
        self._configure_agents_for_project(project_id)
        
        # Proceed with normal start
        super().start_project(project_id)
    
    def _validate_project_documentation(self, project_id: int) -> Dict[str, Any]:
        """
        Validate that project has sufficient documentation to proceed.
        """
        doc_engine = DocumentIngestionEngine(project_id)
        
        # Check for key document types
        required_types = ['requirements', 'architecture']
        recommended_types = ['api_reference', 'specification', 'technical_doc']
        
        found_types = set()
        
        # Query for each type
        for doc_type in required_types + recommended_types:
            docs = doc_engine.query_documents(
                query=f"{doc_type} document",
                document_types=[doc_type],
                top_k=1
            )
            if docs:
                found_types.add(doc_type)
        
        missing_required = [t for t in required_types if t not in found_types]
        missing_recommended = [t for t in recommended_types if t not in found_types]
        
        sufficient = len(missing_required) == 0
        
        return {
            'sufficient': sufficient,
            'found': list(found_types),
            'missing': missing_required,
            'recommended_missing': missing_recommended,
            'message': 'Sufficient documentation' if sufficient else f'Missing required: {missing_required}'
        }
    
    def _configure_agents_for_project(self, project_id: int):
        """
        Configure all agents to use document grounding for this project.
        """
        for agent_type, agent_instance in self.agents.items():
            if isinstance(agent_instance, DocumentGroundedAgent):
                agent_instance.set_project_context(project_id)
                
                if self.strict_mode:
                    agent_instance.enable_strict_mode()
                else:
                    agent_instance.disable_strict_mode()
                
                if self.document_validation_enabled:
                    agent_instance.enable_validation()
    
    def _start_phase(self, phase: ProjectPhase):
        """
        Start phase with document validation gate.
        """
        # Check validation gate for this phase
        required_doc_types = self.validation_gates.get(phase.phase_type, [])
        
        if required_doc_types and self.document_validation_enabled:
            validation = self._validate_phase_documentation(
                phase.project.id,
                phase.phase_type,
                required_doc_types
            )
            
            if not validation['passed']:
                phase.status = 'blocked'
                phase.error_message = validation['message']
                phase.save()
                
                phase.project.status = 'blocked'
                phase.project.metadata['blocking_phase'] = phase.phase_type
                phase.project.metadata['blocking_reason'] = validation['message']
                phase.project.save()
                
                return
        
        # Proceed with normal phase start
        super()._start_phase(phase)
    
    def _validate_phase_documentation(self, project_id: int, phase_type: str,
                                     required_doc_types: List[str]) -> Dict[str, Any]:
        """
        Validate that required documentation exists for a phase.
        """
        doc_engine = DocumentIngestionEngine(project_id)
        
        found = []
        missing = []
        
        for doc_type in required_doc_types:
            docs = doc_engine.query_documents(
                query=f"{phase_type} {doc_type}",
                document_types=[doc_type],
                top_k=1,
                min_priority=70
            )
            
            if docs:
                found.append(doc_type)
            else:
                missing.append(doc_type)
        
        passed = len(missing) == 0
        
        return {
            'passed': passed,
            'found': found,
            'missing': missing,
            'message': 'Documentation validated' if passed else f'Missing: {", ".join(missing)}'
        }
    
    def upload_documents(self, project_id: int, document_paths: List[str]) -> Dict[str, Any]:
        """
        Upload and ingest documents for an existing project.
        """
        result = self._ingest_project_documents(project_id, document_paths)
        
        # Update project metadata
        project = Project.objects.get(id=project_id)
        if 'document_uploads' not in project.metadata:
            project.metadata['document_uploads'] = []
        
        project.metadata['document_uploads'].append({
            'timestamp': datetime.utcnow().isoformat(),
            'result': result
        })
        project.save()
        
        # If project was blocked, try to unblock it
        if project.status == 'blocked':
            validation = self._validate_project_documentation(project_id)
            if validation['sufficient']:
                project.status = 'initialized'
                project.metadata['unblocked_at'] = datetime.utcnow().isoformat()
                project.save()
        
        return result
    
    def enable_strict_mode(self):
        """
        Enable strict mode: blocks execution without sufficient documentation.
        """
        self.strict_mode = True
        for agent in self.agents.values():
            if isinstance(agent, DocumentGroundedAgent):
                agent.enable_strict_mode()
    
    def disable_strict_mode(self):
        """
        Disable strict mode: allows execution with warnings.
        """
        self.strict_mode = False
        for agent in self.agents.values():
            if isinstance(agent, DocumentGroundedAgent):
                agent.disable_strict_mode()
    
    def get_project_documentation_status(self, project_id: int) -> Dict[str, Any]:
        """
        Get comprehensive documentation status for a project.
        """
        doc_engine = DocumentIngestionEngine(project_id)
        
        # Get all documents
        from memory.models import DocumentStore
        documents = DocumentStore.objects.filter(project_id=project_id)
        
        # Group by type
        docs_by_type = {}
        for doc in documents:
            doc_type = doc.document_type
            if doc_type not in docs_by_type:
                docs_by_type[doc_type] = []
            docs_by_type[doc_type].append({
                'title': doc.title,
                'priority': doc.metadata.get('priority', 0),
                'created': doc.created_at.isoformat()
            })
        
        # Overall validation
        validation = self._validate_project_documentation(project_id)
        
        return {
            'total_documents': documents.count(),
            'documents_by_type': docs_by_type,
            'validation': validation,
            'strict_mode': self.strict_mode,
            'validation_enabled': self.document_validation_enabled
        }
