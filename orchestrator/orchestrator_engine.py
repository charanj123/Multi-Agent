from typing import Dict, Any, List, Optional
import json
from datetime import datetime
from django.utils import timezone
from .models import Project, ProjectPhase, TaskQueue, AgentCommunication
from agents.models import Agent, AgentExecution
from agents.specialized_agents import (
    SystemDesignAgent, DatabaseArchitectAgent, APIDesignerAgent,
    ResearchAgent, BackendDeveloperAgent, FrontendDeveloperAgent,
    IntegrationAgent, TesterAgent
)
from memory.vector_store import VectorMemoryStore


class OrchestratorEngine:
    PHASE_ORDER = [
        ('research', 'research'),
        ('system_design', 'system_design'),
        ('database_design', 'db_architect'),
        ('api_design', 'api_designer'),
        ('backend_dev', 'backend_dev'),
        ('frontend_dev', 'frontend_dev'),
        ('integration', 'integrator'),
        ('testing', 'tester'),
    ]
    
    def __init__(self):
        self.memory_store = VectorMemoryStore()
        self.agents = self._initialize_agents()
    
    def _initialize_agents(self) -> Dict[str, Any]:
        return {
            'research': ResearchAgent(),
            'system_design': SystemDesignAgent(),
            'db_architect': DatabaseArchitectAgent(),
            'api_designer': APIDesignerAgent(),
            'backend_dev': BackendDeveloperAgent(),
            'frontend_dev': FrontendDeveloperAgent(),
            'integrator': IntegrationAgent(),
            'tester': TesterAgent(),
        }
    
    def create_project(self, name: str, description: str, requirements: Dict[str, Any], 
                      tech_stack: Optional[Dict[str, Any]] = None) -> Project:
        import os
        from django.conf import settings
        
        workspace_path = os.path.join(settings.PROJECT_WORKSPACE, name.lower().replace(' ', '_'))
        os.makedirs(workspace_path, exist_ok=True)
        
        project = Project.objects.create(
            name=name,
            description=description,
            requirements=requirements,
            tech_stack=tech_stack or {},
            workspace_path=workspace_path,
            status='initialized'
        )
        
        self._create_project_phases(project)
        self.memory_store.create_project_memory(project.id, {
            'name': name,
            'description': description,
            'requirements': requirements
        })
        
        return project
    
    def _create_project_phases(self, project: Project):
        for order, (phase_type, agent_type) in enumerate(self.PHASE_ORDER):
            ProjectPhase.objects.create(
                project=project,
                phase_type=phase_type,
                assigned_agent_type=agent_type,
                order=order,
                status='pending'
            )
    
    def start_project(self, project_id: int):
        project = Project.objects.get(id=project_id)
        project.status = 'planning'
        project.save()
        
        first_phase = project.phases.first()
        if first_phase:
            self._start_phase(first_phase)
    
    def _start_phase(self, phase: ProjectPhase):
        phase.status = 'in_progress'
        phase.started_at = timezone.now()
        phase.save()
        
        phase.project.current_phase = phase.phase_type
        phase.project.status = 'in_progress'
        phase.project.save()
        
        context = self._build_phase_context(phase)
        
        task = TaskQueue.objects.create(
            project=phase.project,
            phase=phase,
            task_type=phase.phase_type,
            agent_type=phase.assigned_agent_type,
            priority='high',
            status='queued',
            task_data={
                'phase_type': phase.phase_type,
                'description': phase.project.description,
                'requirements': phase.project.requirements,
                'context': context
            }
        )
        
        self._execute_task(task)
    
    def _build_phase_context(self, phase: ProjectPhase) -> Dict[str, Any]:
        context = {
            'project_name': phase.project.name,
            'project_description': phase.project.description,
            'requirements': phase.project.requirements,
            'tech_stack': phase.project.tech_stack,
        }
        
        completed_phases = phase.project.phases.filter(
            status='completed',
            order__lt=phase.order
        ).order_by('order')
        
        for completed_phase in completed_phases:
            if completed_phase.output_data:
                context[f'{completed_phase.phase_type}_output'] = completed_phase.output_data
        
        relevant_memory = self.memory_store.query_project_memory(
            phase.project.id,
            phase.phase_type,
            top_k=5
        )
        context['relevant_memory'] = relevant_memory
        
        return context
    
    def _execute_task(self, task: TaskQueue):
        task.status = 'in_progress'
        task.assigned_at = timezone.now()
        task.save()
        
        agent_instance = self.agents.get(task.agent_type)
        if not agent_instance:
            task.status = 'failed'
            task.error_log = f'Agent {task.agent_type} not found'
            task.save()
            return
        
        agent_db = Agent.objects.get(agent_type=task.agent_type)
        agent_db.status = 'working'
        agent_db.current_task_id = str(task.id)
        agent_db.save()
        
        execution = AgentExecution.objects.create(
            agent=agent_db,
            task_id=str(task.id),
            project_id=str(task.project.id),
            input_data=task.task_data,
            status='running',
            started_at=timezone.now()
        )
        
        try:
            result = agent_instance.execute(
                task.task_data,
                task.task_data.get('context', {})
            )
            
            task.status = 'completed'
            task.result_data = result
            task.completed_at = timezone.now()
            task.save()
            
            execution.status = 'completed'
            execution.output_data = result
            execution.completed_at = timezone.now()
            execution.save()
            
            task.phase.output_data = result
            task.phase.status = 'completed'
            task.phase.completed_at = timezone.now()
            task.phase.save()
            
            self.memory_store.store_phase_output(
                task.project.id,
                task.phase.phase_type,
                result
            )
            
            agent_db.status = 'idle'
            agent_db.current_task_id = None
            agent_db.save()
            
            self._check_next_phase(task.phase)
            
        except Exception as e:
            task.status = 'failed'
            task.error_log = str(e)
            task.retry_count += 1
            task.save()
            
            execution.status = 'failed'
            execution.error_message = str(e)
            execution.completed_at = timezone.now()
            execution.save()
            
            agent_db.status = 'idle'
            agent_db.save()
            
            if task.retry_count < task.max_retries:
                task.status = 'retrying'
                task.save()
                self._execute_task(task)
    
    def _check_next_phase(self, completed_phase: ProjectPhase):
        next_phase = completed_phase.project.phases.filter(
            order=completed_phase.order + 1
        ).first()
        
        if next_phase:
            self._start_phase(next_phase)
        else:
            completed_phase.project.status = 'completed'
            completed_phase.project.completed_at = timezone.now()
            completed_phase.project.save()
    
    def get_project_status(self, project_id: int) -> Dict[str, Any]:
        project = Project.objects.get(id=project_id)
        phases = project.phases.all()
        
        return {
            'project': {
                'id': project.id,
                'name': project.name,
                'status': project.status,
                'current_phase': project.current_phase,
                'created_at': project.created_at.isoformat(),
                'updated_at': project.updated_at.isoformat(),
            },
            'phases': [
                {
                    'type': phase.phase_type,
                    'status': phase.status,
                    'agent': phase.assigned_agent_type,
                    'started_at': phase.started_at.isoformat() if phase.started_at else None,
                    'completed_at': phase.completed_at.isoformat() if phase.completed_at else None,
                }
                for phase in phases
            ]
        }
    
    def pause_project(self, project_id: int):
        project = Project.objects.get(id=project_id)
        project.status = 'paused'
        project.save()
    
    def resume_project(self, project_id: int):
        project = Project.objects.get(id=project_id)
        if project.status == 'paused':
            current_phase = project.phases.filter(status='in_progress').first()
            if current_phase:
                project.status = 'in_progress'
            else:
                next_phase = project.phases.filter(status='pending').first()
                if next_phase:
                    self._start_phase(next_phase)
            project.save()
