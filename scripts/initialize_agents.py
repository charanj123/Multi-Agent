#!/usr/bin/env python
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agent_orchestrator.settings')
django.setup()

from agents.models import Agent, AgentModel
from django.conf import settings

AGENT_CONFIGS = [
    {
        'agent_type': 'orchestrator',
        'name': 'Orchestrator Agent',
        'description': 'Central coordinator that manages and routes tasks to specialized agents',
        'model_name': settings.AGENT_MODELS['orchestrator'],
        'capabilities': ['task_routing', 'coordination', 'conflict_resolution', 'progress_tracking'],
        'config': {'max_concurrent_projects': 5}
    },
    {
        'agent_type': 'system_design',
        'name': 'System Design Agent',
        'description': 'Designs high-level system architecture, scalability, and security',
        'model_name': settings.AGENT_MODELS['system_design'],
        'capabilities': ['architecture_design', 'component_definition', 'tech_stack_selection'],
        'config': {'output_formats': ['mermaid', 'markdown', 'json']}
    },
    {
        'agent_type': 'db_architect',
        'name': 'Database & Architecture Agent',
        'description': 'Designs database schemas, indexing, and infrastructure',
        'model_name': settings.AGENT_MODELS['db_architect'],
        'capabilities': ['schema_design', 'migration_scripts', 'indexing_strategy', 'caching_design'],
        'config': {'supported_databases': ['postgresql', 'mongodb', 'redis']}
    },
    {
        'agent_type': 'api_designer',
        'name': 'API Designer Agent',
        'description': 'Designs REST/GraphQL APIs and defines contracts',
        'model_name': settings.AGENT_MODELS['api_designer'],
        'capabilities': ['api_design', 'openapi_specs', 'authentication', 'rate_limiting'],
        'config': {'api_standards': ['REST', 'GraphQL', 'gRPC']}
    },
    {
        'agent_type': 'research',
        'name': 'Research Agent',
        'description': 'Searches for best practices, patterns, and potential issues',
        'model_name': settings.AGENT_MODELS['research'],
        'capabilities': ['web_search', 'paper_analysis', 'best_practices', 'risk_assessment'],
        'config': {'search_depth': 'deep'}
    },
    {
        'agent_type': 'backend_dev',
        'name': 'Backend Developer Agent',
        'description': 'Implements backend services with clean, production-ready code',
        'model_name': settings.AGENT_MODELS['backend_dev'],
        'capabilities': ['code_generation', 'testing', 'error_handling', 'documentation'],
        'config': {'languages': ['python', 'javascript', 'go', 'rust']}
    },
    {
        'agent_type': 'frontend_dev',
        'name': 'Frontend Developer Agent',
        'description': 'Builds scalable frontend with modern frameworks',
        'model_name': settings.AGENT_MODELS['frontend_dev'],
        'capabilities': ['ui_development', 'state_management', 'responsive_design', 'accessibility'],
        'config': {'frameworks': ['react', 'vue', 'next', 'svelte']}
    },
    {
        'agent_type': 'integrator',
        'name': 'Frontend-Backend Integrator Agent',
        'description': 'Ensures seamless integration between frontend and backend',
        'model_name': settings.AGENT_MODELS['integrator'],
        'capabilities': ['contract_validation', 'type_checking', 'e2e_testing', 'auth_flow'],
        'config': {'validation_level': 'strict'}
    },
    {
        'agent_type': 'tester',
        'name': 'QA & Testing Agent',
        'description': 'Generates comprehensive tests and ensures quality',
        'model_name': settings.AGENT_MODELS['tester'],
        'capabilities': ['unit_testing', 'integration_testing', 'e2e_testing', 'load_testing'],
        'config': {'coverage_target': 80, 'test_frameworks': ['pytest', 'jest', 'playwright']}
    }
]

def initialize_agents():
    print("🤖 Initializing AI Agents...")
    
    for config in AGENT_CONFIGS:
        agent, created = Agent.objects.update_or_create(
            agent_type=config['agent_type'],
            defaults={
                'name': config['name'],
                'description': config['description'],
                'model_name': config['model_name'],
                'status': 'idle',
                'capabilities': config['capabilities'],
                'config': config['config']
            }
        )
        
        action = "Created" if created else "Updated"
        print(f"  {action}: {agent.name}")
    
    print("\n✅ Agent initialization complete!")
    print(f"   Total agents: {Agent.objects.count()}")

def initialize_models():
    print("\n📦 Initializing AI Models...")
    
    models_config = [
        {
            'name': 'Phi-3.5 Mini Instruct',
            'model_id': 'microsoft/Phi-3.5-mini-instruct',
            'model_type': 'reasoning',
            'provider': 'huggingface',
            'parameters': {'max_tokens': 2048, 'temperature': 0.7}
        },
        {
            'name': 'Qwen2.5 Coder 7B',
            'model_id': 'Qwen/Qwen2.5-Coder-7B-Instruct',
            'model_type': 'coding',
            'provider': 'huggingface',
            'parameters': {'max_tokens': 4096, 'temperature': 0.7}
        },
        {
            'name': 'MiniMax M2.1',
            'model_id': 'MiniMax-M2.1-FP8-INT4-AWQ',
            'model_type': 'reasoning',
            'provider': 'huggingface',
            'parameters': {'max_tokens': 2048, 'temperature': 0.7}
        }
    ]
    
    for config in models_config:
        model, created = AgentModel.objects.update_or_create(
            model_id=config['model_id'],
            defaults={
                'name': config['name'],
                'model_type': config['model_type'],
                'provider': config['provider'],
                'parameters': config['parameters'],
                'is_active': True
            }
        )
        
        action = "Created" if created else "Updated"
        print(f"  {action}: {model.name}")
    
    print("\n✅ Model initialization complete!")

if __name__ == '__main__':
    initialize_agents()
    initialize_models()
    print("\n🎉 All initialization complete!")
