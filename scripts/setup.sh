#!/bin/bash

set -e

echo "🚀 Setting up Multi-Agent AI Orchestrator..."

echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "📥 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "📋 Copying environment file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration (especially HUGGINGFACE_TOKEN)"
fi

echo "🗄️  Setting up database..."
python manage.py makemigrations
python manage.py migrate

echo "👤 Creating superuser..."
echo "Please create a superuser account:"
python manage.py createsuperuser

echo "🤖 Initializing agents..."
python scripts/initialize_agents.py

echo "📁 Creating workspace directories..."
mkdir -p workspace data/chroma staticfiles

echo "✅ Backend setup complete!"

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the development server:"
echo "  Backend: python manage.py runserver"
echo "  Celery: celery -A agent_orchestrator worker -l info"
echo ""
echo "Or use Docker:"
echo "  docker-compose up"
