# System Architecture Documentation

## Overview

The Multi-Agent AI Orchestrator is a sophisticated system that coordinates multiple specialized AI agents to autonomously develop complete software projects from a single prompt.

## High-Level Architecture

```mermaid
graph TB
     User[User] --> Backend[Django Backend]

     Backend --> Orchestrator[Orchestrator Engine]
    Orchestrator --> AgentManager[Agent Manager]
    
    AgentManager --> Agent1[System Design Agent]
    AgentManager --> Agent2[DB Architect Agent]
    AgentManager --> Agent3[API Designer Agent]
    AgentManager --> Agent4[Research Agent]
    AgentManager --> Agent5[Backend Dev Agent]
    AgentManager --> Agent6[Frontend Dev Agent]
    AgentManager --> Agent7[Integration Agent]
    AgentManager --> Agent8[Tester Agent]
    
    Agent1 -.-> HF[HuggingFace Models]
    Agent2 -.-> HF
    Agent3 -.-> HF
    Agent4 -.-> HF
    Agent5 -.-> HF
    Agent6 -.-> HF
    Agent7 -.-> HF
    Agent8 -.-> HF
    
    AgentManager <--> Memory[Vector Memory Store]
    Memory --> ChromaDB[(ChromaDB)]
    
    Backend --> DB[(PostgreSQL)]
    Backend --> Redis[(Redis)]
    Backend --> Celery[Celery Workers]
    
    Celery --> TaskQueue[Task Queue]
```

## Component Breakdown

### 1. Backend Layer (Django + Channels)

**Apps:**

#### `orchestrator` App
- **Purpose**: Central coordination of all agents and projects
- **Key Models**:
  - `Project`: Stores project metadata and status
  - `ProjectPhase`: Tracks individual phases (research, design, dev, testing)
  - `TaskQueue`: Manages task distribution to agents
  - `AgentCommunication`: Inter-agent messaging
  
- **Orchestrator Engine**: Core logic for:
  - Project lifecycle management
  - Phase sequencing and dependencies
  - Task routing to appropriate agents
  - Error handling and retry logic
  - Progress aggregation

#### `agents` App
- **Purpose**: Agent definitions and execution
- **Key Models**:
  - `Agent`: Agent metadata and configuration
  - `AgentExecution`: Execution history and logs
  - `AgentModel`: AI model configurations

- **Agent Architecture**:
  ```python
  BaseAgent (Abstract)
  ├── SystemDesignAgent
  ├── DatabaseArchitectAgent
  ├── APIDesignerAgent
  ├── ResearchAgent
  ├── BackendDeveloperAgent
  ├── FrontendDeveloperAgent
  ├── IntegrationAgent
  └── TesterAgent
  ```

- Each agent:
  - Loads specific HuggingFace model
  - Has unique system prompt
  - Implements `execute()` method
  - Produces structured JSON output

#### `memory` App
- **Purpose**: Persistent memory and context sharing
- **Key Models**:
  - `ProjectMemory`: Phase outputs and context
  - `AgentMemory`: Agent-specific learnings
  - `DocumentStore`: Documentation and code

- **Vector Store Integration**:
  - ChromaDB for semantic search
  - SentenceTransformers for embeddings
  - RAG pipeline for context retrieval
  - Document chunking and storage

#### `tasks` App
- **Purpose**: Background job processing
- **Celery Tasks**:
  - `process_task_queue`: Polls and assigns tasks
  - `execute_agent_task`: Runs agent execution
  - `monitor_agent_health`: Checks agent status
  - `cleanup_old_executions`: Maintenance
  - `generate_project_report`: Reporting

### 3. Agent Layer

Each agent follows this execution flow:

```
1. Receive task from Orchestrator
2. Load context from Memory Store
3. Query relevant previous outputs
4. Load AI model (if not cached)
5. Generate system prompt + user prompt
6. Execute model inference
7. Parse and validate output
8. Store output in Memory Store
9. Update task status
10. Notify Orchestrator of completion
```

**Agent Specializations:**

| Agent | Model | Input | Output |
|-------|-------|-------|--------|
| System Design | Phi-3.5-mini | Requirements | Architecture docs, diagrams |
| DB Architect | Qwen2.5-Coder-7B | System design | Schema SQL, migrations |
| API Designer | Qwen2.5-Coder-7B | System + DB | OpenAPI specs, endpoints |
| Research | Phi-3.5-mini | Domain keywords | Best practices, risks |
| Backend Dev | Qwen2.5-Coder-7B | API + DB specs | Backend code, tests |
| Frontend Dev | Qwen2.5-Coder-7B | API specs, UX | Frontend code, components |
| Integrator | Qwen2.5-Coder-7B | Frontend + Backend | Integration code, E2E tests |
| Tester | Qwen2.5-Coder-7B | Full codebase | Test suites, bug reports |

### 4. Memory & Context Layer

**Vector Memory Store:**
- Stores embeddings of all project artifacts
- Enables semantic search across phases
- Provides context for agent prompts
- Maintains project knowledge graph

**Memory Flow:**
```
Phase Output → Embed with SentenceTransformer → Store in ChromaDB
Next Phase → Query relevant memories → Inject into prompt → Agent execution
```

### 5. Data Layer

**PostgreSQL Schema:**
- Projects and phases
- Agents and executions
- Task queue and status
- Agent communications
- Memory metadata

**Redis Usage:**
- Celery broker and result backend
- WebSocket channel layer
- Caching for API responses
- Session storage

### 6. Communication Patterns

#### REST API
- Project CRUD operations
- Agent status queries
- Memory queries
- Task management

#### WebSocket
- Real-time project updates
- Agent status changes
- Phase transitions
- Error notifications

#### Inter-Agent Communication
- Through shared memory store
- Via `AgentCommunication` model
- Orchestrator as message broker

## Execution Flow

### Project Creation
```
User submits project
  → Orchestrator creates Project record
  → Creates 8 ProjectPhase records (one per phase)
  → Initializes project memory in ChromaDB
  → Returns project ID to user
```

### Project Execution
```
User starts project
  → Orchestrator marks first phase as "in_progress"
  → Creates TaskQueue entry for phase
  → Celery worker picks up task
  → Executes assigned agent
  → Agent stores output in memory
  → Phase marked "completed"
  → Orchestrator checks dependencies
  → Starts next phase automatically
  → Repeats until all phases complete
```

### Error Handling
```
Agent execution fails
  → Error logged in AgentExecution
  → Retry counter incremented
  → If retries < max_retries:
      → Re-queue task
  → Else:
      → Mark phase as "failed"
      → Pause project
      → Notify user
```

## Scalability Considerations

### Horizontal Scaling
- Multiple Celery workers for parallel execution
- Separate workers per agent type (optional)
- Load balancer for Django instances
- Redis Sentinel for HA

### Vertical Scaling
- GPU allocation for model inference
- Model quantization (FP16, INT8)
- Model caching to reduce load times
- Batch inference where possible

### Storage Optimization
- Vector index optimization in ChromaDB
- Periodic cleanup of old executions
- Workspace garbage collection
- Database query optimization

## Security

- API authentication (optional JWT/OAuth2)
- Rate limiting on endpoints
- Input validation and sanitization
- Workspace isolation per project
- Model output validation
- CORS configuration
- Environment variable protection

## Monitoring & Observability

**Metrics to Track:**
- Agent utilization rate
- Average phase completion time
- Task queue length
- Memory store size
- Model inference latency
- Error rates per agent
- Project success rate

**Logging:**
- Structured logging with context
- Per-agent execution logs
- Task queue events
- WebSocket connection logs
- Database query logs

## Future Enhancements

1. **Agent Collaboration**
   - Direct agent-to-agent communication
   - Collaborative problem solving
   - Peer review between agents

2. **Advanced Memory**
   - Long-term vs short-term memory
   - Memory consolidation
   - Forgetting mechanisms

3. **Fine-tuning Pipeline**
   - Collect successful executions
   - Generate training data
   - Fine-tune models on project-specific patterns

4. **Multi-Project Orchestration**
   - Dependency graphs between projects
   - Shared component libraries
   - Cross-project learning

5. **Deployment Automation**
   - Infrastructure provisioning
   - CI/CD pipeline generation
   - Cloud deployment agents

## Development Guidelines

### Adding a New Agent

1. Create agent class in `agents/specialized_agents.py`
2. Inherit from `BaseAgent`
3. Implement `get_system_prompt()` and `execute()`
4. Add to `AGENT_CONFIGS` in initialization script
5. Update `PHASE_ORDER` in orchestrator if new phase
6. Add tests in `agents/tests/`

### Modifying Orchestration Logic

1. Update `OrchestratorEngine` in `orchestrator/orchestrator_engine.py`
2. Add new phase types to `ProjectPhase.PHASE_TYPES`
3. Update phase dependency logic
4. Add corresponding Celery tasks
5. Update frontend to display new phases

### Extending Memory System

1. Add new methods to `VectorMemoryStore`
2. Create new models in `memory/models.py`
3. Add API endpoints for memory access
4. Update embedding model if needed
5. Optimize ChromaDB indexes

---

This architecture enables autonomous, scalable, and maintainable multi-agent software development with clear separation of concerns and extensibility points.
