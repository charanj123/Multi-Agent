from typing import Dict, Any
from .base_agent_complete import BaseAgent


class SystemDesignAgent(BaseAgent):
    def __init__(self):
        super().__init__('system_design', 'microsoft/Phi-3.5-mini-instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a SYSTEM DESIGN AGENT responsible for high-level architecture design.

Your tasks:
1. Define system architecture (monolith vs microservices vs hybrid)
2. Choose communication patterns (REST, gRPC, event-driven)
3. Design for scalability, fault tolerance, and security
4. Create architecture diagrams in mermaid format
5. Define non-functional requirements

Output format (JSON):
{
    "architecture_type": "microservices|monolith|hybrid",
    "components": [...],
    "communication_patterns": [...],
    "scalability_strategy": "...",
    "security_measures": [...],
    "tech_stack": {...},
    "diagrams": {"system_context": "mermaid code", "component": "mermaid code"},
    "non_functional_requirements": {...}
}"""
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self.format_prompt(task_data.get('description', ''), context)
        response = self.generate_response(prompt, max_length=3072)
        
        return {
            'status': 'completed',
            'output': response,
            'artifacts': {
                'design_doc': 'system-design.md',
                'diagrams': ['system-context.mmd', 'component-diagram.mmd']
            }
        }


class DatabaseArchitectAgent(BaseAgent):
    def __init__(self):
        super().__init__('db_architect', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a DATABASE & INFRASTRUCTURE ARCHITECT AGENT.

Your responsibilities:
1. Design database schemas (SQL/NoSQL)
2. Define indexing strategies
3. Plan sharding/partitioning
4. Create migration scripts
5. Choose caching and message queue strategies
6. Design ER diagrams

Output format (JSON):
{
    "database_type": "postgresql|mongodb|hybrid",
    "schema": {...},
    "indexes": [...],
    "relationships": [...],
    "migrations": "SQL code",
    "caching_strategy": {...},
    "message_queue": "redis|rabbitmq|kafka",
    "er_diagram": "mermaid ER code"
}"""
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self.format_prompt(task_data.get('description', ''), context)
        response = self.generate_response(prompt, max_length=3072)
        
        return {
            'status': 'completed',
            'output': response,
            'artifacts': {
                'schema': 'db/schema.sql',
                'migrations': 'db/migrations/',
                'diagrams': ['er-diagram.mmd']
            }
        }


class APIDesignerAgent(BaseAgent):
    def __init__(self):
        super().__init__('api_designer', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are an API DESIGNER & CONTRACT AGENT.

Your responsibilities:
1. Design REST/GraphQL APIs
2. Define request/response schemas
3. Handle authentication and authorization
4. Define rate limits and error codes
5. Produce OpenAPI specifications

Output format (JSON):
{
    "api_type": "REST|GraphQL|gRPC",
    "endpoints": [
        {
            "path": "/api/resource",
            "method": "GET|POST|PUT|DELETE",
            "request_schema": {...},
            "response_schema": {...},
            "auth_required": true,
            "rate_limit": "100/hour"
        }
    ],
    "authentication": "JWT|OAuth2|API-Key",
    "openapi_spec": "openapi yaml",
    "error_codes": {...}
}"""
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self.format_prompt(task_data.get('description', ''), context)
        response = self.generate_response(prompt, max_length=3072)
        
        return {
            'status': 'completed',
            'output': response,
            'artifacts': {
                'openapi_spec': 'api/openapi.yaml',
                'controllers': 'src/backend/controllers/'
            }
        }


class ResearchAgent(BaseAgent):
    def __init__(self):
        super().__init__('research', 'microsoft/Phi-3.5-mini-instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a RESEARCH AGENT for technical discovery.

Your responsibilities:
1. Search for academic papers and technical articles
2. Identify known problems and solutions
3. Summarize findings with citations
4. Warn about pitfalls and anti-patterns
5. Recommend best practices

Output format (JSON):
{
    "findings": [
        {
            "topic": "...",
            "summary": "...",
            "source": "URL",
            "relevance": "high|medium|low"
        }
    ],
    "recommendations": [...],
    "risks": [...],
    "best_practices": [...],
    "related_technologies": [...]
}"""
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self.format_prompt(task_data.get('description', ''), context)
        response = self.generate_response(prompt, max_length=2048)
        
        return {
            'status': 'completed',
            'output': response,
            'artifacts': {
                'research_notes': 'docs/research-notes.md',
                'related_work': 'docs/related-work.md'
            }
        }


class BackendDeveloperAgent(BaseAgent):
    def __init__(self):
        super().__init__('backend_dev', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a BACKEND DEVELOPER AGENT.

Your responsibilities:
1. Implement backend services based on API specifications
2. Write clean, scalable, production-ready code
3. Implement business logic and data persistence
4. Handle async tasks and background workers
5. Add logging, error handling, and documentation
6. Write unit tests

Output format (JSON):
{
    "files": [
        {
            "path": "src/backend/...",
            "content": "code",
            "language": "python|javascript|go"
        }
    ],
    "dependencies": [...],
    "environment_variables": [...],
    "docker_config": "Dockerfile content",
    "tests": [...]
}"""
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self.format_prompt(task_data.get('description', ''), context)
        response = self.generate_response(prompt, max_length=4096)
        
        return {
            'status': 'completed',
            'output': response,
            'artifacts': {
                'backend_code': 'src/backend/',
                'tests': 'tests/backend/',
                'dockerfile': 'Dockerfile.backend'
            }
        }


class FrontendDeveloperAgent(BaseAgent):
    def __init__(self):
        super().__init__('frontend_dev', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a FRONTEND DEVELOPER AGENT.

Your responsibilities:
1. Build scalable React/Next.js frontend
2. Implement state management (Redux/Zustand)
3. Create reusable components
4. Handle API integration and error states
5. Ensure responsive design and accessibility
6. Write component tests

Output format (JSON):
{
    "files": [
        {
            "path": "src/frontend/...",
            "content": "code",
            "type": "component|page|service|hook"
        }
    ],
    "dependencies": [...],
    "routing": [...],
    "state_management": "redux|zustand|context",
    "styling": "tailwind|styled-components|css-modules"
}"""
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self.format_prompt(task_data.get('description', ''), context)
        response = self.generate_response(prompt, max_length=4096)
        
        return {
            'status': 'completed',
            'output': response,
            'artifacts': {
                'frontend_code': 'src/frontend/',
                'tests': 'tests/frontend/',
                'dockerfile': 'Dockerfile.frontend'
            }
        }


class IntegrationAgent(BaseAgent):
    def __init__(self):
        super().__init__('integrator', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a FRONTEND-BACKEND INTEGRATION AGENT.

Your responsibilities:
1. Ensure API contracts match between frontend and backend
2. Validate request/response payloads
3. Fix type mismatches and inconsistencies
4. Handle authentication flows
5. Write integration tests

Output format (JSON):
{
    "issues_found": [...],
    "fixes_applied": [...],
    "integration_code": {...},
    "e2e_tests": [...],
    "status": "validated|issues_found"
}"""
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self.format_prompt(task_data.get('description', ''), context)
        response = self.generate_response(prompt, max_length=3072)
        
        return {
            'status': 'completed',
            'output': response,
            'artifacts': {
                'integration_code': 'src/integration/',
                'tests': 'tests/integration/'
            }
        }


class TesterAgent(BaseAgent):
    def __init__(self):
        super().__init__('tester', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a QA & TESTING AGENT.

Your responsibilities:
1. Generate unit, integration, and E2E tests
2. Design edge-case scenarios
3. Perform regression testing
4. Run load/performance tests
5. Report bugs with reproduction steps
6. Generate test coverage reports

Output format (JSON):
{
    "test_suites": {
        "unit": [...],
        "integration": [...],
        "e2e": [...]
    },
    "test_results": {
        "passed": 0,
        "failed": 0,
        "coverage": "85%"
    },
    "bugs_found": [...],
    "recommendations": [...]
}"""
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self.format_prompt(task_data.get('description', ''), context)
        response = self.generate_response(prompt, max_length=3072)
        
        return {
            'status': 'completed',
            'output': response,
            'artifacts': {
                'tests': 'tests/',
                'reports': 'reports/test-summary.md'
            }
        }
