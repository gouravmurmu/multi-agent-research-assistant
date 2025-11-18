# Production Deployment Guide

Complete guide to deploying the Research Assistant to production platforms with Redis as a sidecar or managed service.

## Quick Links
- **Docker Compose (VPS/Self-hosted)** - See [Docker Compose](#docker-compose-vps--self-hosted) below
- **AWS ECS (Elastic Container Service)** - See [AWS ECS](#aws-ecs) with Fargate or EC2
- **Kubernetes (EKS, GKE, AKS)** - See [Kubernetes](#kubernetes)
- **Managed Redis** - See [Managed Redis Options](#managed-redis-options)

---

## Docker Compose (VPS / Self-hosted)

### Local Development

```bash
# Clone repository
git clone <repo-url>
cd multi-agent-research-assistant

# Create .env file
cp .env.example .env

# Edit .env with your OPENAI_API_KEY
nano .env

# Start services (Streamlit + Redis)
docker-compose up -d

# View logs
docker-compose logs -f streamlit
docker-compose logs -f redis

# Access Streamlit at http://localhost:8501
# Redis available at localhost:6379

# Stop services
docker-compose down
```

### Production on Single Server (Ubuntu/Debian)

```bash
# Install Docker and Docker Compose
curl -fsSL https://get.docker.com -o get-docker.sh && sh get-docker.sh
sudo usermod -aG docker $USER

# Clone and setup
sudo git clone <repo-url> /opt/research-assistant
cd /opt/research-assistant
sudo cp .env.example .env

# Edit .env with production values
sudo nano .env

# Create systemd service
sudo tee /etc/systemd/system/research-assistant.service > /dev/null <<'EOF'
[Unit]
Description=Research Assistant
After=docker.service

[Service]
Type=simple
WorkingDirectory=/opt/research-assistant
ExecStart=/usr/bin/docker-compose up
ExecStop=/usr/bin/docker-compose down
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl enable research-assistant
sudo systemctl start research-assistant

# Check status
sudo systemctl status research-assistant
sudo journalctl -u research-assistant -f
```

### Production with Nginx Reverse Proxy

```bash
# Install Nginx
sudo apt update && sudo apt install -y nginx certbot python3-certbot-nginx

# Create Nginx config
sudo tee /etc/nginx/sites-available/research-assistant > /dev/null <<'EOF'
upstream streamlit {
    server localhost:8501;
}

server {
    listen 80;
    server_name research.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name research.yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/research.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/research.yourdomain.com/privkey.pem;
    
    add_header Strict-Transport-Security "max-age=31536000" always;
    
    location / {
        proxy_pass http://streamlit;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
EOF

# Enable site and get SSL
sudo ln -s /etc/nginx/sites-available/research-assistant /etc/nginx/sites-enabled/
sudo certbot certonly --nginx -d research.yourdomain.com
sudo systemctl restart nginx
```

**Costs:**
- VPS (t3.micro/1GB): $5-10/month
- Total: $5-10/month

---

## AWS ECS

See detailed setup in `aws-ecs/README.md`

### Option 1: ECS Fargate + ElastiCache (Recommended)
- **Cost:** ~$85-100/month
- **Setup:** 1-2 hours
- **Features:** Serverless, auto-scaling, managed Redis

### Option 2: ECS EC2 + Sidecar Redis
- **Cost:** ~$45-60/month
- **Setup:** 2-3 hours
- **Features:** More control, traditional VM

### Option 3: ECS EC2 + ElastiCache
- **Cost:** ~$60-75/month
- **Setup:** 2-3 hours
- **Features:** Hybrid approach, managed cache

Commands:
```bash
# Build and push to ECR
aws ecr create-repository --repository-name research-assistant
aws ecr get-login-password | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com
docker build -t research-assistant .
docker tag research-assistant:latest <account>.dkr.ecr.us-east-1.amazonaws.com/research-assistant:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/research-assistant:latest

# Create cluster and deploy
aws ecs create-cluster --cluster-name research-assistant-cluster
aws ecs register-task-definition --cli-input-json file://aws-ecs/task-definition.json
aws ecs create-service --cluster research-assistant-cluster --service-name research-assistant-service --task-definition research-assistant:1 --desired-count 2 --launch-type FARGATE
```

#### Option B: Manual Docker Build

```bash
# Build the image
docker build -t multi-agent-research-assistant:latest .

# Run the container
docker run -p 8501:8501 \
  -e OPENAI_API_KEY=sk-your-key \
  -e CHAT_MODEL=gpt-4o-mini \
  -v $(pwd)/data:/app/data \
  multi-agent-research-assistant:latest
```

### 4. Cloud Deployment

#### Deploying to AWS EC2

```bash
# SSH into your EC2 instance
ssh -i your-key.pem ec2-user@your-instance-ip

# Clone the repository
git clone <your-repo-url>
cd multi-agent-research-assistant

# Install Docker
sudo yum update -y
sudo yum install docker -y
sudo systemctl start docker
sudo usermod -a -G docker ec2-user

# Set up environment
cp .env.example .env
nano .env  # Add your OPENAI_API_KEY

# Start with Docker Compose
docker-compose up -d
```

#### Deploying to Heroku

```bash
# Install Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Login to Heroku
heroku login

# Create Heroku app
heroku create your-app-name

# Set environment variables
heroku config:set OPENAI_API_KEY=sk-your-key
heroku config:set CHAT_MODEL=gpt-4o-mini

# Deploy
git push heroku main
```

#### Deploying to AWS ECS/Fargate

```bash
# Build and push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker build -t multi-agent-research-assistant:latest .

docker tag multi-agent-research-assistant:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/multi-agent-research-assistant:latest

docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/multi-agent-research-assistant:latest
```

## Configuration in Production

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | Required | Your OpenAI API key |
| `CHAT_MODEL` | gpt-4o-mini | Chat model to use |
| `EMBEDDING_MODEL` | text-embedding-3-small | Embedding model |
| `ARXIV_MAX_RESULTS` | 5 | Max papers to fetch |
| `DEBUG` | false | Debug mode |

### Performance Tuning

1. **Caching**: Streamlit caches results automatically
2. **FAISS Indexing**: Uses in-memory FAISS for fast retrieval
3. **Batch Processing**: Papers are processed in batches
4. **Rate Limiting**: Consider adding rate limiting for API calls

## Monitoring and Logging

### Docker Container Logs

```bash
# View logs
docker-compose logs -f research-assistant

# View specific container logs
docker logs -f <container-id>
```

### Health Checks

The Docker Compose setup includes health checks that verify the Streamlit app is running:

```bash
# Check container health
docker ps --format "table {{.Names}}\t{{.Status}}"
```

## Troubleshooting

### Issue: "No module named 'app'"
**Solution**: Ensure PYTHONPATH is set to `.` (current directory)

### Issue: "OPENAI_API_KEY not found"
**Solution**: Set the environment variable before running:
```bash
export OPENAI_API_KEY=sk-your-key
```

### Issue: Papers not fetching
**Solution**: Check internet connection and ArXiv availability. Check logs for details.

### Issue: Slow performance
**Solution**: Increase `ARXIV_MAX_RESULTS` in `.env` for caching benefits, or reduce it for faster queries.

## Security Best Practices

1. **API Keys**: Never commit `.env` to version control
2. **Use secrets managers**: AWS Secrets Manager, HashiCorp Vault, etc.
3. **HTTPS**: Use reverse proxy (Nginx) for HTTPS in production
4. **Rate Limiting**: Implement rate limiting for public deployments
5. **Input Validation**: Sanitize user inputs

## Scaling

For production scale:

1. Use **multiple Streamlit instances** behind a load balancer
2. Deploy **Redis** for caching
3. Use **PostgreSQL** for persistent vector store instead of FAISS
4. Implement **queue system** (Celery/RabbitMQ) for async processing
5. Use **CDN** for static assets

## Support

For issues or questions:
- Check logs: `docker-compose logs`
- Review configuration in `.env`
- Test locally first before deploying
