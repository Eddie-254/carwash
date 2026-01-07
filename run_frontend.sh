#!/bin/bash
# Run Frontend Server

cd "$(dirname "$0")/frontend"

echo "🎨 Starting Car Wash Frontend..."
echo ""
echo "Dashboard will be available at: http://localhost:8000"
echo "Press Ctrl+C to stop"
echo ""

python3 -m http.server 8000
