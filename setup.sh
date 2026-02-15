#!/bin/bash

# Viral Content SaaS - Quick Setup Script
# This script helps you set up the development environment quickly

echo "🚀 Viral Content SaaS - Quick Setup"
echo "===================================="
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11 or higher."
    exit 1
fi
echo "✅ Python 3 found"

# Check Node
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18 or higher."
    exit 1
fi
echo "✅ Node.js found"

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker is not installed. Docker is optional but recommended."
else
    echo "✅ Docker found"
fi

echo ""
echo "🔧 Setting up Backend..."

# Backend setup
cd backend

if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Installing Playwright browsers..."
playwright install chromium

# Copy env file
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  Please edit backend/.env with your credentials!"
fi

cd ..

echo ""
echo "🎨 Setting up Frontend..."

# Frontend setup
cd frontend

echo "Installing Node dependencies..."
npm install

# Copy env file
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  Please edit frontend/.env with your credentials!"
fi

cd ..

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "1. Edit backend/.env with your Supabase and API credentials"
echo "2. Edit frontend/.env with your Supabase and API URL"
echo "3. Run the Supabase SQL schema from database/schema.sql"
echo ""
echo "🚀 To start the application:"
echo ""
echo "Option 1 - Docker (Recommended):"
echo "  docker-compose up"
echo ""
echo "Option 2 - Manual:"
echo "  Terminal 1: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
echo "  Terminal 2: cd backend && source venv/bin/activate && celery -A app.tasks.scraping worker --loglevel=info"
echo "  Terminal 3: redis-server"
echo "  Terminal 4: cd frontend && npm run dev"
echo ""
echo "📚 Documentation:"
echo "  - README.md - Project overview"
echo "  - STRUCTURE.md - Code organization"
echo "  - DEPLOYMENT.md - Deployment guide"
echo ""
echo "🎉 Happy coding!"
