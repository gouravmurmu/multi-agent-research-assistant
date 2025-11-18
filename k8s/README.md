# Kubernetes Deployment Guide

## Prerequisites

1. **Kubernetes Cluster** (1.20+)
   - EKS, GKE, AKS, or self-managed
   - kubectl configured with cluster access
   - Helm 3+ (recommended)

2. **Container Registry**
   - Docker Hub, ECR, GCR, or private registry
   - Images pushed and accessible

3. **Storage Class**
   - Default or custom StorageClass for Redis persistence
   - NFS, EBS, or cloud provider equivalent

4. **Ingress Controller** (for external access)
   - nginx-ingress or similar
   - Cert-manager for TLS (optional but recommended)

## Quick Start

### 1. Create Namespace
```bash
kubectl create namespace research-assistant
kubectl label namespace research-assistant name=research-assistant
```

### 2. Create Secrets
```bash
# Create OpenAI API key secret
kubectl create secret generic research-assistant-secret \
  --from-literal=OPENAI_API_KEY=sk-proj-YOUR_KEY \
  --from-literal=REDIS_PASSWORD=redis123 \
  -n research-assistant
```

### 3. Update Container Registry
```bash
# Edit deployment.yaml and replace:
# - your-registry/research-assistant:latest
# - your-registry/research-assistant-api:latest
# With your actual registry URLs
```

### 4. Deploy
```bash
kubectl apply -f deployment.yaml
```

### 5. Verify Deployment
```bash
# Check pods
kubectl get pods -n research-assistant

# Check services
kubectl get svc -n research-assistant

# Check Redis status
kubectl describe statefulset research-assistant-redis -n research-assistant

# View logs
kubectl logs -f deployment/research-assistant-streamlit -n research-assistant
kubectl logs -f statefulset/research-assistant-redis -n research-assistant
```

## Configuration

### Environment Variables
Edit `ConfigMap` in deployment.yaml:
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: research-assistant-config
data:
  EMBEDDING_MAX_RETRIES: "3"
  EMBEDDING_BATCH_SIZE: "32"
  # ... others
```

### Resource Limits
Adjust CPU/Memory in container specs:
```yaml
resources:
  requests:
    memory: "512Mi"
    cpu: "250m"
  limits:
    memory: "1Gi"
    cpu: "1000m"
```

### Replicas
Change desiredCount in Deployment:
```yaml
spec:
  replicas: 2  # Change this
```

### Auto-scaling
HPA scales based on metrics:
- CPU: 70% utilization
- Memory: 80% utilization
- Min: 2 replicas
- Max: 10 replicas

## Ingress Access

### With Ingress (Recommended)
```bash
# Install nginx-ingress controller
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm install ingress-nginx ingress-nginx/ingress-nginx

# Update ingress.yaml with your domain
kubectl apply -f deployment.yaml

# Get ingress IP
kubectl get ingress -n research-assistant
```

### Without Ingress (Port Forward)
```bash
# Forward local port to service
kubectl port-forward svc/research-assistant-streamlit 8501:8501 -n research-assistant

# Access at http://localhost:8501
```

## Data Persistence

### Redis
- Data persisted to `redis-data` PVC
- Survives pod restarts
- Located at `/data` in container

### Application Data
- Currently using `emptyDir` (lost on pod deletion)
- For production, use PVC:
  ```yaml
  - name: app-data
    persistentVolumeClaim:
      claimName: app-data-pvc
  ```

## Monitoring & Logging

### Check Pod Status
```bash
kubectl get pods -n research-assistant
kubectl describe pod POD_NAME -n research-assistant
```

### View Logs
```bash
# Streamlit logs
kubectl logs -f deployment/research-assistant-streamlit -n research-assistant

# API logs
kubectl logs -f deployment/research-assistant-api -n research-assistant

# Redis logs
kubectl logs -f statefulset/research-assistant-redis -n research-assistant

# Previous logs (if crashed)
kubectl logs POD_NAME -n research-assistant --previous
```

### Health Checks
```bash
# Test Streamlit health
kubectl exec -it POD_NAME -n research-assistant -- curl http://localhost:8501/_stcore/health

# Test API health
kubectl exec -it POD_NAME -n research-assistant -- curl http://localhost:8000/health

# Test Redis
kubectl exec -it statefulset/research-assistant-redis-0 -n research-assistant -- redis-cli -a redis123 ping
```

## Scaling

### Manual Scaling
```bash
# Scale to 5 replicas
kubectl scale deployment research-assistant-streamlit --replicas=5 -n research-assistant
```

### Auto-scaling
Enabled by default via HPA. Current policy:
- Target CPU: 70%
- Target Memory: 80%
- Min replicas: 2
- Max replicas: 10

To adjust:
```bash
kubectl autoscale deployment research-assistant-streamlit \
  --min=2 --max=20 \
  --cpu-percent=60 -n research-assistant
```

## Updates & Rollouts

### Rolling Update
```bash
# Update image
kubectl set image deployment/research-assistant-streamlit \
  streamlit=your-registry/research-assistant:v1.1.0 \
  -n research-assistant

# Monitor rollout
kubectl rollout status deployment/research-assistant-streamlit -n research-assistant
```

### Rollback
```bash
# Rollback to previous version
kubectl rollout undo deployment/research-assistant-streamlit -n research-assistant

# Check rollout history
kubectl rollout history deployment/research-assistant-streamlit -n research-assistant
```

## Troubleshooting

### Pods not starting
```bash
# Check events
kubectl describe pod POD_NAME -n research-assistant

# Check logs
kubectl logs POD_NAME -n research-assistant

# Common issues:
# - Image not found: verify image URL and registry access
# - No resources: check node capacity
# - Port conflicts: check service/pod ports
```

### Redis connection issues
```bash
# Test Redis connectivity from pod
kubectl exec -it POD_NAME -n research-assistant -- bash
redis-cli -h research-assistant-redis -a redis123 ping

# Check Redis logs
kubectl logs -f statefulset/research-assistant-redis-0 -n research-assistant
```

### High memory usage
```bash
# Check memory usage
kubectl top pods -n research-assistant

# Increase limits if needed
kubectl set resources deployment research-assistant-streamlit \
  --limits=memory=2Gi,cpu=2000m \
  -n research-assistant
```

## Cost Optimization

1. **Resource Requests/Limits**
   - Set appropriate requests for accurate scheduling
   - Set limits to prevent runaway usage

2. **Pod Disruption Budget**
   ```yaml
   apiVersion: policy/v1
   kind: PodDisruptionBudget
   metadata:
     name: research-assistant-pdb
   spec:
     minAvailable: 1
     selector:
       matchLabels:
         app: research-assistant-streamlit
   ```

3. **Spot/Preemptible Instances**
   - Run on cheaper spot instances
   - Set pod disruption budget for availability

4. **Cluster Autoscaling**
   - Enable cluster autoscaler to scale nodes
   - Remove unused nodes automatically

## Security

1. **NetworkPolicy** enabled
   - Restricts pod-to-pod communication
   - Allows outbound to DNS, HTTPS, Redis

2. **Secrets** managed separately
   - Not embedded in YAML
   - Use Kubernetes Secrets or HashiCorp Vault

3. **RBAC** (recommended setup)
   ```yaml
   kind: Role
   metadata:
     name: research-assistant
   rules:
   - apiGroups: [""]
     resources: ["pods"]
     verbs: ["get", "list"]
   ```

4. **Pod Security**
   - Non-root container user
   - Read-only file system (optional)
   - Network policies enabled

## High Availability

1. **Multiple Replicas**
   - Minimum 2 replicas for Streamlit
   - Redis StatefulSet with persistent volume

2. **Health Checks**
   - Liveness probes restart failed pods
   - Readiness probes prevent traffic to unhealthy pods

3. **Anti-affinity** (optional)
   ```yaml
   affinity:
     podAntiAffinity:
       preferredDuringSchedulingIgnoredDuringExecution:
       - weight: 100
         podAffinityTerm:
           topologyKey: kubernetes.io/hostname
   ```

4. **Pod Disruption Budget**
   - Ensures minimum availability during node maintenance

## Migration from Docker Compose

1. Build images:
   ```bash
   docker build -t your-registry/research-assistant:latest .
   docker build -f Dockerfile.api -t your-registry/research-assistant-api:latest .
   docker push your-registry/research-assistant:latest
   docker push your-registry/research-assistant-api:latest
   ```

2. Update deployment.yaml with your registry

3. Create namespace and deploy:
   ```bash
   kubectl create namespace research-assistant
   kubectl apply -f deployment.yaml
   ```

4. Verify:
   ```bash
   kubectl get all -n research-assistant
   ```
