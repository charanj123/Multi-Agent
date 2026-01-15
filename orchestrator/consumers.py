import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Project, ProjectPhase
from agents.models import Agent


class ProjectConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.project_id = self.scope['url_route']['kwargs']['project_id']
        self.room_group_name = f'project_{self.project_id}'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        project_data = await self.get_project_data()
        await self.send(text_data=json.dumps({
            'type': 'project_status',
            'data': project_data
        }))
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'request_status':
            project_data = await self.get_project_data()
            await self.send(text_data=json.dumps({
                'type': 'project_status',
                'data': project_data
            }))
    
    async def project_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'project_update',
            'data': event['data']
        }))
    
    @database_sync_to_async
    def get_project_data(self):
        try:
            project = Project.objects.get(id=self.project_id)
            phases = list(project.phases.all().values(
                'phase_type', 'status', 'assigned_agent_type', 'order'
            ))
            
            return {
                'id': project.id,
                'name': project.name,
                'status': project.status,
                'current_phase': project.current_phase,
                'phases': phases
            }
        except Project.DoesNotExist:
            return {'error': 'Project not found'}


class OrchestratorStatusConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'orchestrator_status'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        status_data = await self.get_status_data()
        await self.send(text_data=json.dumps({
            'type': 'status_update',
            'data': status_data
        }))
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def status_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'status_update',
            'data': event['data']
        }))
    
    @database_sync_to_async
    def get_status_data(self):
        agents = Agent.objects.all()
        active_projects = Project.objects.filter(status='in_progress').count()
        
        return {
            'agents': [
                {
                    'type': agent.agent_type,
                    'name': agent.name,
                    'status': agent.status,
                    'current_task': agent.current_task_id
                }
                for agent in agents
            ],
            'active_projects': active_projects
        }
