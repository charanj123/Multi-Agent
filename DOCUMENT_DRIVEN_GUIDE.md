# Document-Driven Development Guide

## Overview

This enhanced multi-agent orchestrator is **document-driven**, meaning all agent outputs are grounded in uploaded documentation. This ensures agents never hallucinate features, follow project-specific patterns, and validate outputs against authoritative sources.

## Core Principles

### 1. **Documents are the Source of Truth**
- All uploaded documents are indexed and prioritized
- Agents query documents before generating code
- Outputs reference specific documents
- Validation blocks progress if outputs conflict with docs

### 2. **Document Priority System**
```python
PRIORITIES = {
    'api_reference': 100,      # Highest priority
    'architecture': 95,
    'requirements': 90,
    'specification': 85,
    'design': 80,
    'technical_doc': 75,
    'code_example': 70,
    'research_paper': 65,
    'general': 50              # Lowest priority
}
```

### 3. **Strict Mode vs Permissive Mode**
- **Strict Mode (ON)**: Blocks execution without sufficient documentation
- **Permissive Mode (OFF)**: Allows execution with warnings

## Document Ingestion

### Supported Formats
- `.txt`, `.md` - Text and Markdown
- `.pdf` - PDF documents
- `.json` - JSON files
- `.py`, `.js`, `.ts` - Code files
- `.html`, `.xml` - Markup
- `.yaml`, `.yml` - YAML configs
- `.rst` - reStructuredText

### Uploading Documents

#### Via API
```bash
# Upload files
curl -X POST http://localhost:8000/api/projects/1/upload_documents/ \
  -H "Content-Type: multipart/form-data" \
  -F "documents=@requirements.pdf" \
  -F "documents=@api-spec.yaml" \
  -F "documents=@architecture.md"

# Ingest directory
curl -X POST http://localhost:8000/api/projects/1/ingest_directory/ \
  -H "Content-Type: application/json" \
  -d '{"directory_path": "/path/to/docs"}'
```

#### Programmatically
```python
from orchestrator.document_driven_orchestrator import DocumentDrivenOrchestrator

orchestrator = DocumentDrivenOrchestrator()
project = orchestrator.create_project(
    name="My Project",
    description="Project description",
    requirements={"features": ["auth", "api"]},
    document_paths=[
        "/docs/requirements.md",
        "/docs/api-spec.yaml",
        "/docs/architecture/"
    ]
)
```

## How Agents Use Documents

### 1. **Document Query Phase**
Before generating any output, agents:
```python
# Agent queries relevant documents
documents = agent.document_engine.query_documents(
    query="authentication implementation",
    document_types=['api_reference', 'security'],
    top_k=5,
    min_priority=70  # Only high-priority docs
)
```

### 2. **Context Enhancement**
Documents are injected into prompts:
```
=== AUTHORITATIVE DOCUMENTATION ===
[Document 1: api-spec.yaml (Priority: 100)]
Authentication endpoints:
- POST /api/auth/login
- POST /api/auth/refresh
...

=== TASK ===
Implement authentication system...
```

### 3. **Output Generation**
Agent generates code/design referencing documents:
```json
{
  "implementation": "...",
  "document_references": [
    {
      "document": "api-spec.yaml",
      "type": "api_reference",
      "priority": 100
    }
  ]
}
```

### 4. **Validation Phase**
Output is validated against documents:
```python
validation = agent.validate_output(output, document_context)
if not validation['valid'] and strict_mode:
    return {'status': 'blocked', 'reason': validation['conflicts']}
```

## Document Types & Usage

### API Reference (Priority: 100)
**When to upload:**
- OpenAPI/Swagger specs
- API endpoint documentation
- Request/response schemas

**Used by:**
- API Designer Agent
- Backend Developer Agent
- Integration Agent
- Tester Agent

**Example:**
```yaml
# api-spec.yaml
openapi: 3.0.0
paths:
  /api/users:
    get:
      summary: Get users
      responses:
        200:
          content:
            application/json:
              schema:
                type: array
```

### Architecture (Priority: 95)
**When to upload:**
- System design documents
- Component diagrams
- Technology decisions

**Used by:**
- System Design Agent
- Database Architect Agent

**Example:**
```markdown
# architecture.md
## System Design
- Microservices architecture
- API Gateway pattern
- Event-driven communication
```

### Requirements (Priority: 90)
**When to upload:**
- User stories
- Feature requirements
- Acceptance criteria

**Used by:**
- All agents for context
- Tester Agent for test cases

### Code Examples (Priority: 70)
**When to upload:**
- Implementation patterns
- Best practices
- Library usage examples

**Used by:**
- Backend/Frontend Developer Agents

## Validation Gates

Each project phase has validation gates:

```python
VALIDATION_GATES = {
    'system_design': ['architecture', 'requirements'],
    'database_design': ['architecture', 'requirements', 'api_reference'],
    'api_design': ['requirements', 'specification'],
    'backend_dev': ['api_reference', 'architecture', 'code_example'],
    'frontend_dev': ['api_reference', 'design'],
    'integration': ['api_reference', 'specification'],
    'testing': ['requirements', 'specification']
}
```

**What happens:**
1. Before phase starts, orchestrator checks for required doc types
2. If missing + strict mode ON → Phase blocked
3. If missing + strict mode OFF → Phase proceeds with warnings

## Querying Documents

### Via API
```bash
curl "http://localhost:8000/api/projects/1/query_documents/?query=authentication&types=api_reference&top_k=3"
```

### Response
```json
{
  "query": "authentication",
  "results": [
    {
      "content": "Authentication flow...",
      "metadata": {
        "file_name": "api-spec.yaml",
        "priority": 100,
        "document_type": "api_reference"
      },
      "distance": 0.23
    }
  ],
  "count": 3
}
```

## Document-Driven Workflow

### Standard Project Flow

```mermaid
graph TD
    A[Create Project] --> B{Documents Uploaded?}
    B -->|Yes| C[Ingest & Index]
    B -->|No| D{Strict Mode?}
    D -->|ON| E[Block Project]
    D -->|OFF| F[Proceed with Warnings]
    C --> G[Validate Documentation]
    G --> H{Sufficient?}
    H -->|Yes| I[Start Phase 1: Research]
    H -->|No| D
    I --> J[Agent Queries Docs]
    J --> K[Generate Output]
    K --> L[Validate Output]
    L --> M{Valid?}
    M -->|Yes| N[Next Phase]
    M -->|No| O{Strict Mode?}
    O -->|ON| P[Block Phase]
    O -->|OFF| Q[Proceed with Warnings]
    N --> R{More Phases?}
    R -->|Yes| I
    R -->|No| S[Project Complete]
```

### Example: Starting a Project

```python
# Create project with documents
orchestrator = DocumentDrivenOrchestrator()

# Enable strict mode (recommended)
orchestrator.enable_strict_mode()

# Create project
project = orchestrator.create_project(
    name="E-Commerce API",
    description="RESTful API for e-commerce platform",
    requirements={
        "features": ["products", "cart", "checkout", "payments"],
        "scale": "high"
    },
    document_paths=[
        "./docs/requirements/",
        "./docs/api-specs/",
        "./docs/architecture.md"
    ]
)

# Check documentation status
status = orchestrator.get_project_documentation_status(project.id)
print(f"Sufficient docs: {status['validation']['sufficient']}")
print(f"Missing: {status['validation']['missing']}")

# Start project (will fail if docs insufficient in strict mode)
try:
    orchestrator.start_project(project.id)
except ValueError as e:
    print(f"Blocked: {e}")
    # Upload missing docs...
```

## Best Practices

### 1. **Upload Documents Before Starting**
Always provide:
- Requirements document
- Architecture/design docs
- API specifications (if applicable)
- Code examples (if specific patterns required)

### 2. **Use Appropriate Document Types**
Name files or place in directories to help auto-detection:
- `api-spec.yaml` → Detected as `api_reference`
- `architecture.md` → Detected as `architecture`
- `requirements.txt` → Detected as `requirements`

### 3. **Keep Documents Updated**
- Re-upload if requirements change
- System maintains version history
- Agents always use latest versions

### 4. **Use Strict Mode in Production**
```python
# Enable for production projects
orchestrator.enable_strict_mode()

# Disable for experimental/prototype projects
orchestrator.disable_strict_mode()
```

### 5. **Review Validation Results**
Check agent outputs for:
- `document_references`: Which docs were used
- `validation.conflicts`: Any contradictions found
- `validation.warnings`: Missing information

## Configuration

### Project-Level Settings
```python
# In project metadata
project.metadata['strict_mode'] = True
project.metadata['validation_enabled'] = True
project.metadata['min_document_priority'] = 70
```

### Agent-Level Settings
```python
# Configure individual agents
agent.enable_strict_mode()
agent.enable_validation()
agent.set_project_context(project_id)
```

## Troubleshooting

### "Insufficient documentation" Error
**Problem:** Project blocked due to missing docs
**Solution:**
1. Check required docs: `GET /api/projects/{id}/documentation_status/`
2. Upload missing doc types
3. Or disable strict mode temporarily

### "Output validation failed" Error
**Problem:** Agent output conflicts with docs
**Solution:**
1. Review validation details in agent output
2. Check if documents are up-to-date
3. If docs are wrong, update them
4. If agent is wrong, it will retry

### Documents Not Being Used
**Problem:** Agents not referencing uploaded docs
**Solution:**
1. Verify docs were ingested: Check `ingestion_result`
2. Ensure doc types are correct
3. Check priority levels (need ≥70 by default)
4. Query docs manually to test: `query_documents` endpoint

## Advanced: Custom Document Processors

You can extend document processing:

```python
from memory.document_ingestion import DocumentIngestionEngine

class CustomDocEngine(DocumentIngestionEngine):
    def _parse_document(self, file_path, file_ext):
        if file_ext == '.custom':
            # Custom parsing logic
            return self.parse_custom_format(file_path)
        return super()._parse_document(file_path, file_ext)
```

## API Reference

### Document Management Endpoints

```
POST   /api/projects/{id}/upload_documents/     # Upload files
POST   /api/projects/{id}/ingest_directory/     # Ingest directory
GET    /api/projects/{id}/documentation_status/ # Get doc status
GET    /api/projects/{id}/query_documents/      # Query docs
POST   /api/projects/{id}/toggle_strict_mode/   # Toggle strict mode
POST   /api/validate-output/                    # Validate agent output
GET    /api/document-types/                     # Get available types
```

## Summary

The document-driven approach ensures:
- ✅ **No Hallucinations**: Agents only use documented features
- ✅ **Consistency**: All outputs validated against source of truth
- ✅ **Traceability**: Every output references source documents
- ✅ **Quality**: Validation gates prevent incorrect implementations
- ✅ **Flexibility**: Strict/permissive modes for different use cases

Upload your docs, enable strict mode, and let the agents build exactly what's documented! 🚀
