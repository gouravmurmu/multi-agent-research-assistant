#!/bin/bash

# Production startup script for Multi-Agent Research Assistant

set -e

echo "🚀 Starting Multi-Agent Research Assistant in Production Mode..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "Please create .env file using .env.example as template"
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Check if OPENAI_API_KEY is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  Warning: OPENAI_API_KEY not set. Using stub data for testing."
fi

# Create data directory if it doesn't exist
mkdir -p data

# Install/upgrade dependencies
echo "📦 Installing dependencies..."
pip install --only-binary :all: -r requirements.txt

# Run Streamlit app
echo "✅ Starting Streamlit application..."
streamlit run app/ui/streamlit_app.py \
    --server.port=8501 \
    --server.address=0.0.0.0 \
    --logger.level=info \
    --client.showErrorDetails=false
