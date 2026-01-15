from celery import shared_task
from django.utils import timezone
from orchestrator.models import TaskQueue, Project, ProjectPhase
from agents.models import Agent, AgentExecution
from orchestrator.orchestrator_engine import OrchestratorEngine


@shared_task
def process_task_queue():
    queued_tasks = TaskQueue.objects.filter(status='queued').order_by('-priority', 'created_at')[:10]
    
    for task in queued_tasks:
        execute_agent_task.delay(task.id)


@shared_task
def execute_agent_task(task_id):
    try:
        task = TaskQueue.objects.get(id=task_id)
        orchestrator = OrchestratorEngine()
        orchestrator._execute_task(task)
    except TaskQueue.DoesNotExist:
        pass
    except Exception as e:
        print(f"Error executing task {task_id}: {str(e)}")


@shared_task
def monitor_agent_health():
    agents = Agent.objects.filter(status='working')
    
    for agent in agents:
        if agent.current_task_id:
            try:
                task = TaskQueue.objects.get(id=agent.current_task_id)
                if task.status == 'completed' or task.status == 'failed':
                    agent.status = 'idle'
                    agent.current_task_id = None
                    agent.save()
            except TaskQueue.DoesNotExist:
                agent.status = 'idle'
                agent.current_task_id = None
                agent.save()


@shared_task
def cleanup_old_executions(days=30):
    from datetime import timedelta
    cutoff_date = timezone.now() - timedelta(days=days)
    
    AgentExecution.objects.filter(
        completed_at__lt=cutoff_date,
        status='completed'
    ).delete()


@shared_task
def generate_project_report(project_id):
    try:
        project = Project.objects.get(id=project_id)
        phases = project.phases.all()
        
        report = {
            'project_name': project.name,
            'status': project.status,
            'phases': [],
            'total_duration': None
        }
        
        for phase in phases:
            if phase.completed_at and phase.started_at:
                duration = (phase.completed_at - phase.started_at).total_seconds()
            else:
                duration = None
            
            report['phases'].append({
                'name': phase.phase_type,
                'status': phase.status,
                'duration_seconds': duration,
                'agent': phase.assigned_agent_type
            })
        
        if project.completed_at and project.created_at:
            report['total_duration'] = (project.completed_at - project.created_at).total_seconds()
        
        return report
    except Project.DoesNotExist:
        return {'error': 'Project not found'}
