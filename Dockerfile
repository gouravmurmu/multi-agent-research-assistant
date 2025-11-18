FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies + create directories + non-root user
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /app/data /app/logs \
    && useradd -m -u 1000 appuser && chown -R appuser:appuser /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies with binary wheels only (no compilation)
RUN pip install --no-cache-dir --only-binary :all: -r requirements.txt

# Copy application code
COPY . /app

# Run as non-root user for security
USER appuser

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Default command runs Streamlit UI
CMD ["streamlit", "run", "app/ui/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]

