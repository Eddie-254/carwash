#!/bin/bash
# Quick Start Script for Car Wash Management System

echo "🚗 Car Wash Management System - Quick Start"
echo "==========================================="
echo ""

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL is not installed. Please install it first:"
    echo "   sudo apt update"
    echo "   sudo apt install postgresql postgresql-contrib"
    exit 1
fi

echo "✅ PostgreSQL found"
echo ""

# Check if database exists
if sudo -u postgres psql -lqt | cut -d \| -f 1 | grep -qw carwash_db; then
    echo "⚠️  Database 'carwash_db' already exists"
    read -p "Do you want to recreate it? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Dropping existing database..."
        sudo -u postgres psql -c "DROP DATABASE IF EXISTS carwash_db;"
        sudo -u postgres psql -c "DROP USER IF EXISTS carwash_user;"
    else
        echo "Skipping database creation..."
        echo ""
        echo "🎉 Database setup complete!"
        echo ""
        echo "Next steps:"
        echo "1. Configure M-Pesa credentials in .env file"
        echo "2. Run: ./run_backend.sh (in one terminal)"
        echo "3. Run: ./run_frontend.sh (in another terminal)"
        echo ""
        exit 0
    fi
fi

# Create database and user
echo "📊 Creating database and user..."
sudo -u postgres psql << EOF
CREATE DATABASE carwash_db;
CREATE USER carwash_user WITH PASSWORD 'carwash_pass';
GRANT ALL PRIVILEGES ON DATABASE carwash_db TO carwash_user;
\c carwash_db
GRANT ALL ON SCHEMA public TO carwash_user;
GRANT CREATE ON SCHEMA public TO carwash_user;
\q
EOF

echo "✅ Database created"

# Initialize schema using postgres user to avoid peer authentication
echo "📋 Initializing database schema..."
sudo -u postgres psql -d carwash_db -f database/schema.sql

if [ $? -eq 0 ]; then
    echo "✅ Schema initialized successfully"
    
    # Grant permissions on all tables to carwash_user
    echo "🔐 Setting up permissions..."
    sudo -u postgres psql -d carwash_db << EOF
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO carwash_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO carwash_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO carwash_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO carwash_user;
\q
EOF
    echo "✅ Permissions configured"
else
    echo "❌ Failed to initialize schema"
    exit 1
fi

echo ""
echo "🎉 Database setup complete!"
echo ""
echo "Next steps:"
echo "1. Configure M-Pesa credentials in .env file"
echo "2. Run: ./run_backend.sh (in one terminal)"
echo "3. Run: ./run_frontend.sh (in another terminal)"
echo ""
