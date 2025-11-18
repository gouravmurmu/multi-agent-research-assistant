# Production Environment Configuration Examples

## Docker Compose Production (.env.prod)

```bash
# === OpenAI Configuration ===
OPENAI_API_KEY=sk-proj-YOUR-API-KEY-HERE
CHAT_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small

# === Redis Configuration ===
REDIS_PASSWORD=your-secure-random-password-32-chars
REDIS_URL=redis://:your-secure-random-password-32-chars@redis:6379/0

# === Embedding Configuration ===
EMBEDDING_MAX_RETRIES=3
EMBEDDING_BACKOFF_BASE=1.0
EMBEDDING_BACKOFF_MAX=10.0
EMBEDDING_BATCH_SIZE=32
EMBEDDING_DEGRADED_TTL=3600

# === Application Configuration ===
DEBUG=false
PYTHONUNBUFFERED=1

# === Streamlit Configuration ===
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
STREAMLIT_SERVER_HEADLESS=true
```

## AWS Environment (.env.aws)

```bash
# === AWS Configuration ===
AWS_REGION=us-east-1
AWS_ACCOUNT_ID=123456789012

# === OpenAI Configuration ===
# Use AWS Secrets Manager instead of .env for security
# OPENAI_API_KEY is injected from secrets manager

# === ElastiCache Redis ===
REDIS_URL=redis://research-assistant-redis.xxx.ng.0001.use1.cache.amazonaws.com:6379
REDIS_PASSWORD=your-elasticache-password

# === ECS Configuration ===
ECS_CLUSTER_NAME=research-assistant-cluster
ECS_SERVICE_NAME=research-assistant-service
ECS_TASK_DEFINITION=research-assistant:1

# === Application Configuration ===
DEBUG=false
EMBEDDING_MAX_RETRIES=3
EMBEDDING_BATCH_SIZE=32

# === Logging ===
LOG_GROUP=/ecs/research-assistant
```

## Kubernetes Configuration (k8s/.env.k8s)

```bash
# === Container Registry ===
REGISTRY=your-registry.azurecr.io
IMAGE_TAG=v1.0.0

# === Kubernetes Configuration ===
NAMESPACE=research-assistant
REPLICAS=3

# === OpenAI (from Secret) ===
# kubectl create secret generic research-assistant-secret \
#   --from-literal=OPENAI_API_KEY=sk-proj-xxx

# === Redis (StatefulSet or managed) ===
REDIS_URL=redis://:redis123@research-assistant-redis:6379/0

# === Application Configuration ===
DEBUG=false
EMBEDDING_BATCH_SIZE=32

# === Resource Limits ===
MEMORY_REQUEST=512Mi
MEMORY_LIMIT=1Gi
CPU_REQUEST=250m
CPU_LIMIT=1000m
```

## Performance Tuning

### For Low Traffic (< 10 requests/hour)
```bash
EMBEDDING_BATCH_SIZE=8
EMBEDDING_MAX_RETRIES=2
EMBEDDING_BACKOFF_BASE=0.5
# Single container: docker-compose up (no scaling)
```

### For Medium Traffic (10-100 requests/hour)
```bash
EMBEDDING_BATCH_SIZE=16
EMBEDDING_MAX_RETRIES=3
EMBEDDING_BACKOFF_BASE=1.0
# Docker Compose: 1 container + sidecar Redis
# Kubernetes: 2-3 replicas
# AWS: t3.medium EC2 or 1 vCPU Fargate
```

### For High Traffic (100+ requests/hour)
```bash
EMBEDDING_BATCH_SIZE=32
EMBEDDING_MAX_RETRIES=3
EMBEDDING_BACKOFF_BASE=1.0
EMBEDDING_DEGRADED_TTL=1800  # Shorter TTL for better cache hit
# Kubernetes: 5-10 replicas with HPA
# AWS: 2-4 vCPU Fargate or c5.xlarge EC2
# Redis: Managed ElastiCache (not sidecar)
```

## Security Checklist

- [ ] OpenAI API key stored in secrets manager (not .env)
- [ ] Redis password set to 32+ random characters
- [ ] TLS/SSL enabled for all external connections
- [ ] Firewall rules restrict Redis port to containers only
- [ ] Container images scanned for vulnerabilities
- [ ] Non-root user running containers
- [ ] Log aggregation configured
- [ ] Monitoring and alerting enabled
- [ ] Backup strategy implemented
- [ ] Disaster recovery plan documented

## Deployment Checklist

- [ ] Environment variables configured
- [ ] Container images built and pushed to registry
- [ ] Database/cache migrations applied
- [ ] Health checks verified
- [ ] Logging and monitoring working
- [ ] Backups configured and tested
- [ ] Load balancer configured
- [ ] SSL certificates installed
- [ ] DNS records updated
- [ ] Documentation updated
- [ ] Team trained on runbooks

## Cost Estimation

### Minimal Setup (Docker Compose on VPS)
```
VPS (1GB/1 vCPU):     $5-10/month
Managed Domain:       $1-2/month
SSL (Let's Encrypt):  Free
Total:                ~$10/month
```

### Small Production (AWS ECS Fargate)
```
Fargate (1 vCPU, 2GB, 2 tasks): $50-70/month
Load Balancer:                  $16/month
Data Transfer:                  $5-10/month
Total:                          ~$75/month
```

### Production with Auto-scaling (Kubernetes EKS)
```
EKS Cluster (2-10 nodes):  $100-150/month
Load Balancer:             $16-20/month
Data Transfer:             $10-20/month
Total:                     ~$150/month
```

### Production with Managed Services (AWS)
```
ECS Fargate (2 vCPU, 4GB): $100-150/month
ElastiCache Redis:         $15-50/month
Load Balancer:             $16/month
Data Transfer:             $5-10/month
Total:                     ~$150/month
```

## Monitoring Queries

### CloudWatch (AWS)
```bash
# CPU Usage
aws cloudwatch get-metric-statistics \
  --namespace AWS/ECS \
  --metric-name CPUUtilization \
  --dimensions Name=ServiceName,Value=research-assistant-service \
  --start-time 2025-11-19T00:00:00Z \
  --end-time 2025-11-20T00:00:00Z \
  --period 3600 \
  --statistics Average

# Memory Usage
aws cloudwatch get-metric-statistics \
  --namespace AWS/ECS \
  --metric-name MemoryUtilization \
  --dimensions Name=ServiceName,Value=research-assistant-service \
  --start-time 2025-11-19T00:00:00Z \
  --end-time 2025-11-20T00:00:00Z \
  --period 3600 \
  --statistics Average
```

### Kubernetes
```bash
# Pod CPU/Memory
kubectl top pods -n research-assistant

# Node CPU/Memory
kubectl top nodes

# Events
kubectl get events -n research-assistant --sort-by='.lastTimestamp'
```

## Rollback Procedure

### Docker Compose
```bash
# Restore previous version
docker-compose down
git checkout HEAD~1 docker-compose.yml
docker-compose up -d
docker-compose logs -f
```

### Kubernetes
```bash
# View rollout history
kubectl rollout history deployment/research-assistant-streamlit -n research-assistant

# Rollback to previous version
kubectl rollout undo deployment/research-assistant-streamlit -n research-assistant

# Rollback to specific revision
kubectl rollout undo deployment/research-assistant-streamlit --to-revision=2 -n research-assistant
```

### AWS ECS
```bash
# View deployment history
aws ecs describe-services \
  --cluster research-assistant-cluster \
  --services research-assistant-service

# Update to previous task definition
aws ecs update-service \
  --cluster research-assistant-cluster \
  --service research-assistant-service \
  --task-definition research-assistant:1

# Monitor rollout
aws ecs describe-services \
  --cluster research-assistant-cluster \
  --services research-assistant-service
```

## Support and Troubleshooting

### Connection Issues
```bash
# Test Redis connectivity
redis-cli -h localhost -p 6379 ping

# Test OpenAI API
curl https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY"

# Test container health
docker-compose ps
kubectl get pods -n research-assistant
```

### Performance Issues
```bash
# Check container logs for errors
docker-compose logs streamlit
kubectl logs -f deployment/research-assistant-streamlit -n research-assistant

# Monitor resource usage
docker stats
kubectl top pods -n research-assistant

# Check Redis memory
redis-cli info memory
```

### Common Issues

1. **Redis connection timeout**
   - Check REDIS_URL format
   - Verify Redis container/service is running
   - Check firewall rules and security groups

2. **High memory usage**
   - Reduce EMBEDDING_BATCH_SIZE
   - Implement more aggressive caching
   - Add memory limits to container

3. **Slow embeddings**
   - Check OpenAI API status
   - Verify network connectivity
   - Review EMBEDDING_BACKOFF_BASE settings
   - Increase batch size if quota available

4. **Authentication errors**
   - Verify OPENAI_API_KEY is set
   - Check API key has billing enabled
   - Confirm API key has correct permissions
