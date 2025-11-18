#!/bin/bash
# deploy.sh - Deployment automation script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
DEPLOYMENT_TYPE=${1:-docker-compose}
ENVIRONMENT=${2:-production}

echo -e "${YELLOW}=== Research Assistant Deployment Script ===${NC}"
echo "Type: $DEPLOYMENT_TYPE"
echo "Environment: $ENVIRONMENT"
echo ""

# Function to print colored output
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    case $DEPLOYMENT_TYPE in
        docker-compose)
            if ! command -v docker-compose &> /dev/null; then
                log_error "Docker Compose is not installed"
                exit 1
            fi
            ;;
        kubernetes)
            if ! command -v kubectl &> /dev/null; then
                log_error "kubectl is not installed"
                exit 1
            fi
            ;;
        aws)
            if ! command -v aws &> /dev/null; then
                log_error "AWS CLI is not installed"
                exit 1
            fi
            ;;
    esac
    
    log_info "All prerequisites met"
}

# Validate environment
validate_environment() {
    log_info "Validating environment..."
    
    if [ ! -f ".env.$ENVIRONMENT" ]; then
        log_error ".env.$ENVIRONMENT not found"
        exit 1
    fi
    
    source ".env.$ENVIRONMENT"
    
    if [ -z "$OPENAI_API_KEY" ]; then
        log_error "OPENAI_API_KEY not set"
        exit 1
    fi
    
    if [ -z "$REDIS_PASSWORD" ]; then
        log_warn "REDIS_PASSWORD not set, using default"
    fi
    
    log_info "Environment valid"
}

# Deploy with Docker Compose
deploy_docker_compose() {
    log_info "Deploying with Docker Compose..."
    
    # Load environment
    export $(cat .env.$ENVIRONMENT | xargs)
    
    # Build images
    log_info "Building Docker images..."
    docker-compose build
    
    # Start services
    log_info "Starting services..."
    docker-compose up -d
    
    # Wait for services to be healthy
    log_info "Waiting for services to be healthy..."
    sleep 5
    
    # Check health
    if docker-compose ps | grep -q "healthy"; then
        log_info "Services are healthy"
    else
        log_warn "Some services may not be healthy yet"
        docker-compose ps
    fi
    
    # Show URLs
    log_info "Deployment complete!"
    echo -e "Streamlit UI: ${GREEN}http://localhost:8501${NC}"
    echo -e "Redis: ${GREEN}localhost:6379${NC}"
}

# Deploy with Kubernetes
deploy_kubernetes() {
    log_info "Deploying with Kubernetes..."
    
    # Check kubeconfig
    if ! kubectl cluster-info &> /dev/null; then
        log_error "Cannot connect to Kubernetes cluster"
        exit 1
    fi
    
    # Load environment
    export $(cat .env.$ENVIRONMENT | xargs)
    
    # Create namespace
    log_info "Creating namespace..."
    kubectl create namespace research-assistant --dry-run=client -o yaml | kubectl apply -f -
    
    # Create secrets
    log_info "Creating secrets..."
    kubectl delete secret research-assistant-secret -n research-assistant --ignore-not-found
    kubectl create secret generic research-assistant-secret \
        --from-literal=OPENAI_API_KEY="$OPENAI_API_KEY" \
        --from-literal=REDIS_PASSWORD="$REDIS_PASSWORD" \
        -n research-assistant
    
    # Deploy
    log_info "Deploying to Kubernetes..."
    kubectl apply -f k8s/deployment.yaml
    
    # Wait for rollout
    log_info "Waiting for deployment to be ready..."
    kubectl rollout status deployment/research-assistant-streamlit -n research-assistant
    
    # Show URLs
    log_info "Deployment complete!"
    echo ""
    kubectl get svc -n research-assistant
}

# Deploy to AWS ECS
deploy_aws_ecs() {
    log_info "Deploying to AWS ECS..."
    
    # Load environment
    export $(cat .env.$ENVIRONMENT | xargs)
    
    # Create ECR repository
    log_info "Creating ECR repository..."
    aws ecr create-repository --repository-name research-assistant --region us-east-1 || true
    
    # Login to ECR
    log_info "Logging in to ECR..."
    aws ecr get-login-password --region us-east-1 | \
        docker login --username AWS --password-stdin \
        $(aws sts get-caller-identity --query Account --output text).dkr.ecr.us-east-1.amazonaws.com
    
    # Build and push image
    log_info "Building and pushing Docker image..."
    docker build -t research-assistant:latest .
    docker tag research-assistant:latest \
        $(aws sts get-caller-identity --query Account --output text).dkr.ecr.us-east-1.amazonaws.com/research-assistant:latest
    docker push \
        $(aws sts get-caller-identity --query Account --output text).dkr.ecr.us-east-1.amazonaws.com/research-assistant:latest
    
    # Create ECS cluster
    log_info "Creating ECS cluster..."
    aws ecs create-cluster --cluster-name research-assistant-cluster --region us-east-1 || true
    
    # Register task definition
    log_info "Registering task definition..."
    aws ecs register-task-definition \
        --cli-input-json file://aws-ecs/task-definition.json \
        --region us-east-1
    
    # Create service
    log_info "Creating ECS service..."
    aws ecs create-service \
        --cluster research-assistant-cluster \
        --service-name research-assistant-service \
        --task-definition research-assistant:1 \
        --desired-count 2 \
        --launch-type FARGATE \
        --region us-east-1 || \
    aws ecs update-service \
        --cluster research-assistant-cluster \
        --service research-assistant-service \
        --task-definition research-assistant:1 \
        --region us-east-1
    
    log_info "Deployment complete!"
    log_info "Monitor at: https://console.aws.amazon.com/ecs"
}

# Verify deployment
verify_deployment() {
    log_info "Verifying deployment..."
    
    case $DEPLOYMENT_TYPE in
        docker-compose)
            if docker-compose ps | grep -q "research-assistant-ui"; then
                log_info "Streamlit container is running"
            fi
            if docker-compose ps | grep -q "redis"; then
                log_info "Redis container is running"
            fi
            ;;
        kubernetes)
            log_info "Pods:"
            kubectl get pods -n research-assistant
            log_info "Services:"
            kubectl get svc -n research-assistant
            ;;
        aws)
            aws ecs describe-services \
                --cluster research-assistant-cluster \
                --services research-assistant-service \
                --region us-east-1 \
                --query 'services[0].[serviceName,status,desiredCount,runningCount]' \
                --output table
            ;;
    esac
    
    log_info "Verification complete"
}

# Cleanup
cleanup() {
    log_info "Cleaning up..."
    
    case $DEPLOYMENT_TYPE in
        docker-compose)
            docker-compose down
            ;;
        kubernetes)
            kubectl delete namespace research-assistant --ignore-not-found
            ;;
        aws)
            log_warn "AWS resources must be cleaned up manually in AWS Console"
            ;;
    esac
    
    log_info "Cleanup complete"
}

# Main execution
main() {
    check_prerequisites
    validate_environment
    
    case $DEPLOYMENT_TYPE in
        docker-compose)
            deploy_docker_compose
            ;;
        kubernetes)
            deploy_kubernetes
            ;;
        aws)
            deploy_aws_ecs
            ;;
        *)
            log_error "Unknown deployment type: $DEPLOYMENT_TYPE"
            echo "Usage: ./deploy.sh [docker-compose|kubernetes|aws] [environment]"
            exit 1
            ;;
    esac
    
    verify_deployment
}

# Run main
main "$@"
