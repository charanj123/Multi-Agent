# Multi-Agent AI Orchestrator

A fully autonomous, production-ready multi-agent software development system that coordinates specialized AI agents to design, build, integrate, test, and document complete software projects from a single prompt.

## 🌟 Features

### Specialized AI Agents
- **System Design Agent** - Defines architecture, scalability, and tech stack
- **Database & Architecture Agent** - Designs schemas, migrations, and infrastructure
- **API Designer Agent** - Creates REST/GraphQL APIs with OpenAPI specs
- **Research Agent** - Finds best practices, patterns, and solutions
- **Backend Developer Agent** - Implements clean, production-ready backend code
- **Frontend Developer Agent** - Builds modern UI with React/Next.js
- **Integration Agent** - Ensures seamless frontend-backend integration
- **QA & Testing Agent** - Generates comprehensive test suites

### Core Capabilities
- 🤖 **8 Specialized Agents** working autonomously
- 🧠 **Multiple HuggingFace Models** (Qwen2.5-Coder, Phi-3.5, MiniMax)
- 💾 **Vector Memory Store** with ChromaDB for agent collaboration
- 🔄 **Real-time Updates** via WebSocket connections
- 📊 **Progress Tracking** with phase-by-phase execution
- 🔍 **RAG Pipeline** for documentation-based code generation
- 🐳 **Docker Support** for easy deployment
- 🎯 **Task Queue** with Celery for background processing

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Django Backend + Channels                    │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Orchestrator Engine                         │  │
│  │  (Coordinates agents, manages project phases)         │  │
│  └────────┬────────────────────────┬────────────────────┘  │
│           │                        │                        │
│  ┌────────▼────────┐     ┌────────▼────────┐              │
│  │  Agent Manager   │     │  Memory Store    │              │
│  │  (8 AI Agents)   │◄────┤  (ChromaDB +     │              │
│  └──────────────────┘     │   PostgreSQL)    │              │
│                            └──────────────────┘              │
└───────────────────────────────────────────────────────────┘
          │                          │
     ┌────▼────┐              ┌─────▼──────┐
     │  Redis  │              │ PostgreSQL │
     │  Cache  │              │  Database  │
     └─────────┘              └────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
cd /home/blackbuck/Videos/agent

# Copy environment files
cp .env.example .env

# Update .env with your HuggingFace token
nano .env  # Add HUGGINGFACE_TOKEN=your_token_here

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Initialize agents
docker-compose exec backend python scripts/initialize_agents.py
```

Access the application:
- Backend API: http://localhost:8000/api/
- Django Admin: http://localhost:8000/admin/

### Option 2: Manual Setup

```bash
# Make setup script executable
chmod +x scripts/setup.sh

# Run setup
./scripts/setup.sh

# Start services in separate terminals:

# Terminal 1: Django Backend
source venv/bin/activate
python manage.py runserver

# Terminal 2: Celery Worker
source venv/bin/activate
celery -A agent_orchestrator worker -l info

# Terminal 3: Celery Beat (scheduler)
source venv/bin/activate
celery -A agent_orchestrator beat -l info
```

## 📖 Usage

### Creating a Project

**Via API:**

```bash
curl -X POST http://localhost:8000/api/projects/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "E-Commerce Platform",
    "description": "A scalable e-commerce platform with user auth, product catalog, and payment processing",
    "requirements": {
      "features": ["user_authentication", "product_catalog", "shopping_cart", "payment_gateway"],
      "scale": "medium",
      "users": "10000+"
    },
    "tech_stack": {
      "backend": "Django",
      "frontend": "React",
      "database": "PostgreSQL"
    }
  }'
```

### Project Phases

The orchestrator executes projects in phases:

1. **Research** - Gathers best practices and patterns
2. **System Design** - Creates architecture and components
3. **Database Design** - Designs schemas and migrations
4. **API Design** - Defines endpoints and contracts
5. **Backend Development** - Implements services
6. **Frontend Development** - Builds UI components
7. **Integration** - Connects frontend and backend
8. **Testing** - Generates and runs test suites

### Monitoring Progress

- **WebSocket Updates**: Receive live phase updates
- **Detailed Status**: View per-phase execution details via API
- **Agent Status**: Monitor what each agent is doing via API

## 🔧 Configuration

### Environment Variables

```env
# Django
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=agent_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/0

# HuggingFace
HUGGINGFACE_TOKEN=your_hf_token_here

# Paths
CHROMA_PERSIST_DIR=/app/data/chroma
PROJECT_WORKSPACE=/app/workspace

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### Agent Model Configuration

Edit `agent_orchestrator/settings.py`:

```python
AGENT_MODELS = {
    'orchestrator': 'microsoft/Phi-3.5-mini-instruct',
    'system_design': 'MiniMax-M2.1-FP8-INT4-AWQ',
    'db_architect': 'Qwen/Qwen2.5-Coder-7B-Instruct',
    'api_designer': 'Qwen/Qwen2.5-Coder-7B-Instruct',
    'research': 'MiniMax-M2.1-FP8-INT4-AWQ',
    'backend_dev': 'Qwen/Qwen2.5-Coder-7B-Instruct',
    'frontend_dev': 'Qwen/Qwen2.5-Coder-7B-Instruct',
    'integrator': 'Qwen/Qwen2.5-Coder-7B-Instruct',
    'tester': 'Qwen/Qwen2.5-Coder-7B-Instruct',
}
```

## 🧪 API Documentation

### Projects

```bash
# List all projects
GET /api/projects/

# Get project details
GET /api/projects/{id}/

# Create project
POST /api/projects/

# Start project execution
POST /api/projects/{id}/start/

# Pause project
POST /api/projects/{id}/pause/

# Resume project
POST /api/projects/{id}/resume/

# Get detailed status
GET /api/projects/{id}/detailed_status/
```

### Agents

```bash
# List all agents
GET /api/agents/

# Get agent status overview
GET /api/agents/status_overview/

# Execute agent task
POST /api/agents/{id}/execute/
```

### Memory

```bash
# Query project memory
POST /api/memory/query/
{
  "project_id": 1,
  "query": "authentication implementation",
  "top_k": 5
}

# Query documents
POST /api/memory/query-documents/
{
  "project_id": 1,
  "query": "API design patterns",
  "top_k": 5
}
```

## 🔌 WebSocket API

### Connect to Project Updates

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/orchestrator/project/1/');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Project update:', data);
};

// Request status
ws.send(JSON.stringify({ type: 'request_status' }));
```

### Connect to Orchestrator Status

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/orchestrator/status/');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Orchestrator status:', data);
};
```

## 📁 Project Structure

```
agent/
├── agent_orchestrator/      # Django project settings
├── agents/                  # Agent models and implementations
│   ├── specialized_agents.py  # 8 specialized agent classes
│   └── base_agent_complete.py # Base agent architecture
├── orchestrator/            # Central coordination logic
│   ├── orchestrator_engine.py # Main orchestration engine
│   └── consumers.py          # WebSocket consumers
├── memory/                  # Vector store and memory
│   └── vector_store.py      # ChromaDB integration
├── tasks/                   # Celery tasks
│   └── celery_tasks.py      # Background job definitions
├── scripts/                 # Setup and initialization
│   ├── setup.sh            # Full setup script
│   └── initialize_agents.py # Agent initialization
├── workspace/              # Generated project workspaces
├── data/                   # ChromaDB persistent storage
├── docker-compose.yml      # Docker orchestration
├── Dockerfile.backend      # Backend container
└── requirements.txt        # Python dependencies
```

## 🤝 Contributing

This is a complete, production-ready system. To extend functionality:

1. **Add new agent types** in `agents/specialized_agents.py`
2. **Extend orchestration** logic in `orchestrator/orchestrator_engine.py`
3. **Add new models** by updating `AGENT_MODELS` in settings
4. **Enhance memory** with custom vector store implementations

## 📝 Example Projects

### SaaS Application

```json
{
  "name": "Project Management SaaS",
  "description": "Multi-tenant project management platform with real-time collaboration",
  "requirements": {
    "features": ["user_auth", "projects", "tasks", "real_time_chat", "file_upload"],
    "scale": "large",
    "tenancy": "multi-tenant"
  },
  "tech_stack": {
    "backend": "Django",
    "frontend": "Next.js",
    "database": "PostgreSQL",
    "cache": "Redis",
    "storage": "S3"
  }
}
```

### Mobile API Backend

```json
{
  "name": "Social Media API",
  "description": "RESTful API for social media mobile app",
  "requirements": {
    "features": ["posts", "comments", "likes", "following", "notifications"],
    "scale": "high",
    "realtime": true
  },
  "tech_stack": {
    "backend": "FastAPI",
    "database": "PostgreSQL",
    "cache": "Redis",
    "queue": "Celery"
  }
}
```

## 🐛 Troubleshooting

### Models not loading
- Ensure `HUGGINGFACE_TOKEN` is set correctly
- Check GPU availability with `torch.cuda.is_available()`
- Try smaller models if GPU memory is limited

### Database connection errors
- Verify PostgreSQL is running: `systemctl status postgresql`
- Check database credentials in `.env`
- Run migrations: `python manage.py migrate`

### WebSocket connection failed
- Ensure Redis is running: `redis-cli ping`
- Check CORS settings in `settings.py`
- Verify Channels configuration

### Agent execution timeout
- Increase Celery task timeout in `settings.py`
- Check model inference speed
- Consider using quantized models

## 📄 License

This project is provided as-is for educational and development purposes.

## 🎯 Roadmap

- [ ] Add support for more AI models (GPT-4, Claude, Gemini)
- [ ] Implement fine-tuning pipeline for agents
- [ ] Add code review agent
- [ ] Implement deployment agent (AWS, GCP, Azure)
- [ ] Add monitoring and observability agent
- [ ] Support for more programming languages
- [ ] Multi-project orchestration
- [ ] Agent collaboration improvements

## 📞 Support

For issues, questions, or contributions, please refer to the documentation or create an issue in the project repository.

---

**Built with ❤️ using Django, HuggingFace Transformers, and ChromaDB**
# Multi-Agent
# Multi-Agent
