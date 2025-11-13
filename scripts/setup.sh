#!/bin/bash

# Setup script for AI Gateway Router
# This script helps set up the development environment

set -e

echo "🚀 AI Gateway Router - Setup Script"
echo "===================================="
echo ""

# Check for required tools
check_command() {
    if ! command -v $1 &> /dev/null; then
        echo "❌ $1 is not installed. Please install it first."
        exit 1
    else
        echo "✅ $1 is installed"
    fi
}

echo "Checking dependencies..."
check_command python3
check_command node
check_command npm
check_command docker
check_command docker-compose
echo ""

# Backend setup
echo "📦 Setting up backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit backend/.env and add your API keys!"
else
    echo "✅ .env file already exists"
fi

cd ..
echo ""

# Frontend setup
echo "🎨 Setting up frontend..."
cd frontend

echo "Installing Node dependencies..."
npm install

if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
else
    echo "✅ .env file already exists"
fi

cd ..
echo ""

# Make scripts executable
echo "🔧 Making scripts executable..."
chmod +x scripts/*.sh
chmod +x scripts/*.py
echo ""

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit backend/.env and add your Groq API key:"
echo "   - GROQ_API_KEY (get it free at https://console.groq.com)"
echo ""
echo "2. Start the services:"
echo "   Option A (Docker): docker-compose up -d"
echo "   Option B (Manual):"
echo "     - Backend: cd backend && source venv/bin/activate && python -m uvicorn app.main:app --reload"
echo "     - Frontend: cd frontend && npm run dev"
echo ""
echo "3. Access the application:"
echo "   - Dashboard: http://localhost:3000"
echo "   - API Docs: http://localhost:8000/docs"
echo ""
