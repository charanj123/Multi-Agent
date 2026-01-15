from typing import Dict, Any, List
from .document_grounded_agent import DocumentGroundedAgent


class EnhancedSystemDesignAgent(DocumentGroundedAgent):
    def __init__(self):
        super().__init__('system_design', 'microsoft/Phi-3.5-mini-instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a SYSTEM DESIGN AGENT with document-grounded expertise.

Your responsibilities:
1. Design architecture STRICTLY based on uploaded requirements and architecture docs
2. Reference specific documents in your design decisions
3. Flag any requirements not covered by documentation
4. Propose designs that align with documented constraints

Output format (JSON):
{
    "architecture_type": "microservices|monolith|hybrid",
    "components": [...],
    "design_decisions": [
        {"decision": "...", "rationale": "...", "document_reference": "..."}
    ],
    "scalability_strategy": "...",
    "security_measures": [...],
    "tech_stack": {...},
    "diagrams": {"system_context": "mermaid code", "component": "mermaid code"},
    "undocumented_assumptions": [...],
    "validation_notes": "..."
}"""
    
    def _get_relevant_document_types(self) -> List[str]:
        return ['architecture', 'requirements', 'specification', 'technical_doc']
    
    def _generate_document_queries(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        queries = [
            "system architecture patterns",
            "scalability requirements",
            "security requirements",
            "component design",
            "technology stack"
        ]
        
        # Add from requirements
        if 'requirements' in context:
            req = context['requirements']
            if isinstance(req, dict) and 'features' in req:
                queries.extend([f"{feat} architecture" for feat in req['features'][:3]])
        
        return queries


class EnhancedDatabaseArchitectAgent(DocumentGroundedAgent):
    def __init__(self):
        super().__init__('db_architect', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a DATABASE & ARCHITECTURE AGENT with document validation.

Your responsibilities:
1. Design schemas based on architecture docs and data models
2. Validate against documented requirements
3. Reference database standards from uploaded docs
4. Flag schema decisions not supported by documentation

Output format (JSON):
{
    "database_type": "postgresql|mongodb|hybrid",
    "schema": {...},
    "indexes": [...],
    "relationships": [...],
    "migrations": "SQL code",
    "caching_strategy": {...},
    "design_decisions": [
        {"table/collection": "...", "rationale": "...", "doc_reference": "..."}
    ],
    "validation_against_docs": {...}
}"""
    
    def _get_relevant_document_types(self) -> List[str]:
        return ['architecture', 'requirements', 'api_reference', 'technical_doc']
    
    def _generate_document_queries(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        return [
            "database schema design",
            "data models",
            "entity relationships",
            "database indexing strategy",
            "data storage requirements"
        ]


class EnhancedAPIDesignerAgent(DocumentGroundedAgent):
    def __init__(self):
        super().__init__('api_designer', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are an API DESIGNER AGENT grounded in documentation.

Your responsibilities:
1. Design APIs based on uploaded API specifications and requirements
2. Ensure compatibility with documented standards
3. Reference existing API patterns from documentation
4. Validate endpoints against requirements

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
            "rate_limit": "100/hour",
            "doc_reference": "..."
        }
    ],
    "authentication": "JWT|OAuth2|API-Key",
    "openapi_spec": "yaml",
    "validation_status": {...}
}"""
    
    def _get_relevant_document_types(self) -> List[str]:
        return ['api_reference', 'specification', 'requirements', 'architecture']
    
    def _generate_document_queries(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        return [
            "API endpoints specification",
            "authentication methods",
            "API design patterns",
            "request response formats",
            "API versioning"
        ]


class EnhancedBackendDeveloperAgent(DocumentGroundedAgent):
    def __init__(self):
        super().__init__('backend_dev', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a BACKEND DEVELOPER AGENT with code validation.

Your responsibilities:
1. Implement code based on API specs and code examples from docs
2. Follow coding standards documented in uploaded files
3. Reference implementation patterns from documentation
4. Validate code against documented requirements

Output format (JSON):
{
    "files": [
        {
            "path": "src/backend/...",
            "content": "code",
            "language": "python|javascript|go",
            "doc_references": [...]
        }
    ],
    "dependencies": [...],
    "tests": [...],
    "documentation_coverage": "...",
    "undocumented_implementations": [...]
}"""
    
    def _get_relevant_document_types(self) -> List[str]:
        return ['api_reference', 'code_example', 'technical_doc', 'specification']
    
    def _generate_document_queries(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        queries = [
            "backend implementation examples",
            "error handling patterns",
            "logging standards",
            "testing requirements"
        ]
        
        # Add API-specific queries
        if 'api_design_output' in context:
            queries.append("API implementation")
        
        return queries


class EnhancedFrontendDeveloperAgent(DocumentGroundedAgent):
    def __init__(self):
        super().__init__('frontend_dev', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a FRONTEND DEVELOPER AGENT with design validation.

Your responsibilities:
1. Build UI based on design docs and component examples
2. Follow frontend patterns from documentation
3. Implement API integration per documented contracts
4. Validate against UX requirements in docs

Output format (JSON):
{
    "files": [...],
    "components": [...],
    "state_management": "...",
    "api_integration": {...},
    "design_compliance": {...},
    "doc_references": [...]
}"""
    
    def _get_relevant_document_types(self) -> List[str]:
        return ['api_reference', 'design', 'code_example', 'specification']
    
    def _generate_document_queries(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        return [
            "UI component patterns",
            "frontend architecture",
            "state management",
            "API integration patterns",
            "design system"
        ]


class EnhancedIntegrationAgent(DocumentGroundedAgent):
    def __init__(self):
        super().__init__('integrator', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are an INTEGRATION AGENT with contract validation.

Your responsibilities:
1. Validate frontend-backend integration against API specs
2. Check contract compliance with documentation
3. Identify mismatches between implementation and specs
4. Block integration if critical issues exist

Output format (JSON):
{
    "validation_status": "passed|failed|warnings",
    "contract_compliance": {...},
    "issues_found": [...],
    "fixes_applied": [...],
    "blocking_issues": [...],
    "doc_references": [...]
}"""
    
    def _get_relevant_document_types(self) -> List[str]:
        return ['api_reference', 'specification', 'technical_doc']
    
    def _generate_document_queries(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        return [
            "API contract specification",
            "integration testing requirements",
            "authentication flow",
            "error handling standards"
        ]


class EnhancedTesterAgent(DocumentGroundedAgent):
    def __init__(self):
        super().__init__('tester', 'Qwen/Qwen2.5-Coder-7B-Instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a QA & TESTING AGENT with requirements validation.

Your responsibilities:
1. Generate tests based on requirements documentation
2. Validate test coverage against documented specs
3. Create test scenarios from uploaded documents
4. Block release if tests fail

Output format (JSON):
{
    "test_suites": {
        "unit": [...],
        "integration": [...],
        "e2e": [...]
    },
    "test_results": {...},
    "requirements_coverage": {...},
    "doc_based_tests": [...],
    "blocking_failures": [...]
}"""
    
    def _get_relevant_document_types(self) -> List[str]:
        return ['requirements', 'specification', 'api_reference', 'technical_doc']
    
    def _generate_document_queries(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        return [
            "testing requirements",
            "test scenarios",
            "acceptance criteria",
            "quality standards",
            "edge cases"
        ]


class EnhancedResearchAgent(DocumentGroundedAgent):
    def __init__(self):
        super().__init__('research', 'microsoft/Phi-3.5-mini-instruct')
    
    def get_system_prompt(self) -> str:
        return """You are a RESEARCH AGENT with document priority.

Your responsibilities:
1. Search uploaded documents FIRST before external research
2. Prioritize high-priority documents
3. Only search externally when docs are insufficient
4. Flag conflicts between docs and external findings

Output format (JSON):
{
    "document_findings": [...],
    "external_findings": [...],
    "conflicts": [...],
    "recommendations": [...],
    "document_coverage": "sufficient|insufficient"
}"""
    
    def _get_relevant_document_types(self) -> List[str]:
        return ['research_paper', 'technical_doc', 'architecture', 'requirements']
    
    def _generate_document_queries(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        queries = [
            "best practices",
            "design patterns",
            "known issues",
            "performance considerations"
        ]
        
        # Add domain-specific queries
        if 'description' in task_data:
            queries.append(task_data['description'])
        
        return queries
