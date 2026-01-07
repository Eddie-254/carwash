#!/bin/bash
# Run Backend Server

cd "$(dirname "$0")"

echo "🚀 Starting Car Wash Backend Server..."
echo ""

# Activate virtual environment
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Creating it..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Copying from .env.example..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file with your M-Pesa credentials before proceeding!"
    echo "   Press Ctrl+C to stop and edit .env, or Enter to continue with defaults..."
    read
fi

echo "Starting Flask server on http://localhost:5000"
echo "Press Ctrl+C to stop"
echo ""

cd backend
python app.py
