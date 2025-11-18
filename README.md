# Multi-Agent Research Assistant

A production-ready, AI-powered research assistant that automatically fetches, processes, and summarizes academic papers using Retrieval-Augmented Generation (RAG) and multi-agent AI.

## 🌟 Features

- **🔍 Paper Fetching**: Automatically fetch papers from ArXiv
- **📄 Smart Chunking**: Split papers into optimal chunks for processing
- **🧠 AI Embeddings**: Generate semantic embeddings using OpenAI
- **⚡ Vector Search**: Fast similarity search with FAISS
- **📝 Auto-Summarization**: Generate structured summaries using GPT-4
- **🎯 Real Data**: Fetches actual papers with real summaries (with OpenAI API key)
- **📊 No Compilation**: Binary-only dependencies - instant setup

## 🚀 Quick Start

### Local Development

```bash
# Clone and setup
git clone <repo-url>
cd multi-agent-research-assistant
cp .env.example .env

# Add your OpenAI API key to .env
# OPENAI_API_KEY=sk-your-key-here

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\Activate.ps1

# Install dependencies (binary wheels only - no compilation needed!)
pip install --only-binary :all: -r requirements.txt

# Run the app
streamlit run app/ui/streamlit_app.py
```

Visit `http://localhost:8501`

### Docker Deployment

```bash
# Using Docker Compose (recommended)
cp .env.example .env
# Edit .env with your OPENAI_API_KEY
docker-compose up

# Access at http://localhost:8501
```

## 📋 Production Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed instructions on:
- AWS EC2 deployment
- Heroku deployment
- ECS/Fargate deployment
- Environment configuration
- Monitoring and logging
- Security best practices

## 🔧 Configuration

### Environment Variables

```env
# Required
OPENAI_API_KEY=sk-your-key-here

# Optional (defaults shown)
CHAT_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
ARXIV_MAX_RESULTS=5
DEBUG=false
```

## 📚 Project Structure

