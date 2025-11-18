# AWS ECS Task Definition for Research Assistant

This directory contains AWS ECS task definitions and deployment configurations for running the Research Assistant on AWS.

## Files

### task-definition.json
Main ECS task definition with:
- Streamlit UI container
- FastAPI backend container (optional)
- Redis sidecar container
- CloudWatch logging
- Environment variable configuration
- Resource limits and health checks

### service.json
ECS service configuration with:
- Load balancer integration
- Auto-scaling policy
- Service discovery
- Task placement strategy

### cluster.json
ECS cluster configuration with:
- Capacity provider settings
- Monitoring and logging
- VPC and security group settings

## Deployment Options

### Option 1: AWS ECS on EC2
```bash
# Create cluster
aws ecs create-cluster --cluster-name research-assistant-cluster

# Register task definition
aws ecs register-task-definition --cli-input-json file://task-definition.json

# Create service
aws ecs create-service \
  --cluster research-assistant-cluster \
  --service-name research-assistant-service \
  --task-definition research-assistant:1 \
  --desired-count 1 \
  --launch-type EC2
```

### Option 2: AWS ECS Fargate (Serverless)
```bash
aws ecs create-service \
  --cluster research-assistant-cluster \
  --service-name research-assistant-service \
  --task-definition research-assistant:1 \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

### Option 3: AWS ElastiCache for Redis
For production, replace sidecar Redis with managed AWS ElastiCache:

```bash
# Create Redis cluster
aws elasticache create-cache-cluster \
  --cache-cluster-id research-assistant-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1 \
  --security-group-ids sg-xxx

# Update REDIS_URL in task definition
REDIS_URL=redis://research-assistant-redis.xxx.cache.amazonaws.com:6379
```

## Environment Variables

Set in `.env.aws`:
```
OPENAI_API_KEY=sk-proj-xxx
REDIS_PASSWORD=your-secure-password
REDIS_URL=redis://redis:6379/0  # Or ElastiCache endpoint
CHAT_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
DEBUG=false
```

## Monitoring

### CloudWatch Logs
- Streamlit logs: `/ecs/research-assistant/streamlit`
- API logs: `/ecs/research-assistant/api`
- Redis logs: `/ecs/research-assistant/redis`

### CloudWatch Metrics
- CPU usage
- Memory usage
- Task count
- Service deployment status

### Auto-scaling
Configured to scale based on:
- CPU threshold: 70%
- Memory threshold: 80%
- Min tasks: 1
- Max tasks: 5

## Cost Estimation

### AWS Fargate
- vCPU: $0.04366/hour (1 vCPU)
- Memory: $0.004731/hour (2 GB)
- Running 24/7: ~$50-70/month
- Total with data transfer: ~$80-100/month

### AWS ECS EC2 + RDS
- t3.medium EC2: ~$30/month
- RDS (managed Redis): ~$15/month
- Data transfer: ~$5-10/month
- Total: ~$50-55/month

### AWS ElastiCache
- cache.t3.micro: ~$15/month
- Data transfer: ~$5/month

## Security Best Practices

1. ✅ Non-root container user
2. ✅ Environment variables for secrets (use AWS Secrets Manager)
3. ✅ Security groups restrict traffic to necessary ports
4. ✅ CloudWatch logs encrypted
5. ✅ Container images scanned for vulnerabilities
6. ✅ Task IAM roles with minimal permissions

## Secrets Management

Instead of `.env` files, use AWS Secrets Manager:

```bash
# Create secret
aws secretsmanager create-secret \
  --name research-assistant/openai-key \
  --secret-string "sk-proj-xxx"

# Reference in task definition
"secrets": [
  {
    "name": "OPENAI_API_KEY",
    "valueFrom": "arn:aws:secretsmanager:region:account:secret:research-assistant/openai-key"
  }
]
```

## Deployment Workflow

1. Build and push images to ECR:
   ```bash
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin xxx.dkr.ecr.us-east-1.amazonaws.com
   docker build -t research-assistant:latest .
   docker tag research-assistant:latest xxx.dkr.ecr.us-east-1.amazonaws.com/research-assistant:latest
   docker push xxx.dkr.ecr.us-east-1.amazonaws.com/research-assistant:latest
   ```

2. Update task definition with new image
3. Update service to use new task definition
4. Monitor deployment progress in ECS console

## Troubleshooting

### Task fails to start
```bash
# Check task logs
aws ecs describe-tasks --cluster research-assistant-cluster --tasks task-arn
aws logs tail /ecs/research-assistant/streamlit --follow
```

### Redis connectivity issues
```bash
# Check Redis security group
aws ec2 describe-security-groups --group-ids sg-xxx

# Test connection from task
aws ecs execute-command --cluster research-assistant-cluster --task task-arn \
  --container streamlit --interactive --command "/bin/bash"
redis-cli -h redis ping
```

### High CPU/Memory usage
- Reduce Streamlit worker threads
- Reduce embedding batch size
- Increase task memory/CPU allocation
- Implement caching more aggressively
