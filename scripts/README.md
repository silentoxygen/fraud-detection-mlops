# Deployment Scripts

This directory contains **automation scripts** for deploying, managing, and maintaining the fraud detection MLOps platform. These scripts provide a **controlled, reproducible** way to set up the entire infrastructure.

## 📁 Directory Structure

```
scripts/
├── setup_phase1.sh       # Prerequisites and Minikube setup
├── deploy_phase1.sh      # Core infrastructure deployment
├── setup_phase2.sh       # Kubeflow prerequisites
├── deploy_phase2.sh      # Kubeflow installation
├── deploy_phase3.sh      # MLflow deployment
├── deploy_phase4.sh      # Feast feature store
├── setup_phase5.sh       # Great Expectations setup
├── deploy_phase6.sh      # Pipeline deployment
├── deploy_phase8.sh      # Model serving (KServe)
├── deploy_phase9.sh      # Monitoring stack
└── README.md            # This file
```

## Script Categories

### Setup Scripts (`setup_*.sh`)
**Purpose**: Prepare the environment and install prerequisites

- `setup_phase1.sh`: Minikube, kubectl, Helm installation
- `setup_phase2.sh`: Kubeflow dependencies and certificates
- `setup_phase5.sh`: Great Expectations initialization

### Deployment Scripts (`deploy_*.sh`)
**Purpose**: Deploy services and infrastructure components

- `deploy_phase1.sh`: PostgreSQL, MinIO, Redis
- `deploy_phase2.sh`: Kubeflow Pipelines and Katib
- `deploy_phase3.sh`: MLflow with tracking server
- `deploy_phase4.sh`: Feast feature store
- `deploy_phase6.sh`: Fraud detection pipelines
- `deploy_phase8.sh`: KServe model serving
- `deploy_phase9.sh`: Prometheus, Grafana, Loki

## Deployment Workflow

### Phase 1: Foundation
```bash
# Setup local environment
./scripts/setup_phase1.sh

# Deploy core infrastructure
./scripts/deploy_phase1.sh
```

**What gets deployed:**
- PostgreSQL database
- MinIO object storage
- Redis for Feast online store
- Network policies and RBAC

### Phase 2: ML Platform
```bash
# Prepare Kubeflow
./scripts/setup_phase2.sh

# Deploy Kubeflow
./scripts/deploy_phase2.sh
```

**What gets deployed:**
- Kubeflow Pipelines UI
- Katib hyperparameter tuning
- Kubeflow RBAC and profiles

### Phase 3: Experiment Tracking
```bash
./scripts/deploy_phase3.sh
```

**What gets deployed:**
- MLflow tracking server
- PostgreSQL backend
- MinIO artifact storage

### Phase 4: Feature Store
```bash
./scripts/deploy_phase4.sh
```

**What gets deployed:**
- Feast core services
- Online serving (Redis)
- Offline store (Parquet files)

### Phase 5: Data Validation
```bash
./scripts/setup_phase5.sh
```

**What gets deployed:**
- Great Expectations checkpoints
- Data validation suites
- Validation pipeline components

### Phase 6: ML Pipelines
```bash
./scripts/deploy_phase6.sh
```

**What gets deployed:**
- Fraud detection pipeline
- Monitoring pipeline
- Pipeline components and Docker images

### Phase 8: Model Serving
```bash
./scripts/deploy_phase8.sh
```

**What gets deployed:**
- KServe controller
- Istio service mesh
- Model serving infrastructure

### Phase 9: Monitoring
```bash
./scripts/deploy_phase9.sh
```

**What gets deployed:**
- Prometheus metrics collection
- Grafana dashboards
- Loki log aggregation
- Alert manager

## 🔧 Script Architecture

### Common Patterns

All scripts follow consistent patterns:

```bash
#!/bin/bash
set -euo pipefail  # Strict error handling

# Color output functions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Prerequisites check
check_prerequisites() {
    log_info "Checking prerequisites..."
    # Implementation
}

# Main deployment function
deploy_service() {
    log_info "Deploying service..."
    # Implementation
}

# Verification function
verify_deployment() {
    log_info "Verifying deployment..."
    # Implementation
}

# Main execution
main() {
    check_prerequisites
    deploy_service
    verify_deployment
    log_info "Deployment completed successfully!"
}

main "$@"
```

### Error Handling

```bash
# Exit on any error
set -e

# Trap for cleanup on error
trap 'log_error "Deployment failed! Check logs above." >&2' ERR

# Command with error checking
kubectl apply -f manifest.yaml || {
    log_error "Failed to apply manifest"
    exit 1
}
```

### Logging and Output

```bash
# Structured logging
log_info "Starting deployment of $SERVICE_NAME"
log_warn "This operation may take several minutes"
log_error "Deployment failed with exit code $?"

# Progress indicators
echo -n "Waiting for pods to be ready..."
kubectl wait --for=condition=ready pod -l app=mlflow --timeout=300s
echo " Done!"
```

## 📊 Script Details

### setup_phase1.sh
**Purpose**: Set up local development environment

**Actions:**
- Install Minikube if not present
- Configure Minikube with adequate resources
- Install kubectl and Helm
- Enable required Minikube addons
- Verify cluster health

**Prerequisites:**
- macOS with Homebrew
- At least 8 CPU cores, 32GB RAM available

### deploy_phase1.sh
**Purpose**: Deploy core infrastructure services

**Actions:**
- Create `fraud-infra` namespace
- Deploy PostgreSQL with persistent storage
- Deploy MinIO with S3 API
- Deploy Redis for Feast
- Apply network policies
- Create service accounts and RBAC

**Verification:**
- Check pod status
- Test database connectivity
- Verify S3 API access

### setup_phase2.sh
**Purpose**: Prepare for Kubeflow installation

**Actions:**
- Install kustomize
- Generate SSL certificates
- Create Kubeflow profiles
- Configure OIDC (if needed)

### deploy_phase2.sh
**Purpose**: Install Kubeflow Pipelines

**Actions:**
- Deploy Kubeflow manifests using kustomize
- Configure pipeline persistence
- Set up Katib for hyperparameter tuning
- Create default user profile

**Verification:**
- Access Kubeflow UI
- Test pipeline creation
- Verify Katib functionality

## 🔍 Monitoring & Debugging

### Script Logging

All scripts generate detailed logs:

```bash
# Run with verbose output
bash -x ./scripts/deploy_phase1.sh

# Redirect logs
./scripts/deploy_phase1.sh 2>&1 | tee deployment.log
```

### Health Checks

Scripts include health verification:

```bash
# Check pod status
kubectl get pods -n fraud-infra

# Check service endpoints
kubectl get svc -n fraud-infra

# Test service connectivity
curl http://mlflow.fraud-infra.svc.cluster.local:5000/health
```

### Troubleshooting

Common issues and solutions:

1. **Minikube resource issues**
   ```bash
   # Check resources
   minikube status
   kubectl describe nodes

   # Increase resources
   minikube stop
   minikube start --cpus=12 --memory=48g
   ```

2. **Helm deployment failures**
   ```bash
   # Check Helm status
   helm list -A
   helm status mlflow -n fraud-infra

   # Debug template rendering
   helm template mlflow ./infra/helm/mlflow --debug
   ```

3. **Service connectivity issues**
   ```bash
   # Check network policies
   kubectl get networkpolicies -n fraud-infra

   # Test DNS resolution
   kubectl run test --image=busybox --rm -it -- nslookup mlflow.fraud-infra.svc.cluster.local
   ```

## Emergency Procedures

### Rollback Deployment

```bash
# Rollback specific release
helm rollback mlflow 1 -n fraud-infra

# Uninstall problematic service
helm uninstall mlflow -n fraud-infra

# Clean up resources
kubectl delete pvc -l app=mlflow -n fraud-infra
```

### Full Platform Reset

```bash
# Stop Minikube
minikube stop

# Delete cluster
minikube delete

# Restart fresh
./scripts/setup_phase1.sh
```

## 🔧 Script Maintenance

### Adding New Scripts

1. **Follow naming convention**: `deploy_phase{N}.sh` or `setup_phase{N}.sh`
2. **Include error handling**: Use `set -euo pipefail`
3. **Add logging**: Use consistent log functions
4. **Include verification**: Test deployment success
5. **Update documentation**: Add to this README

### Script Testing

```bash
# Syntax check
bash -n ./scripts/deploy_phase1.sh

# Dry run (if supported)
./scripts/deploy_phase1.sh --dry-run

# Test in isolated namespace
kubectl create namespace test
# Modify script to use test namespace
./scripts/deploy_phase1.sh
```

## Performance Optimization

### Parallel Deployments

```bash
# Deploy multiple services concurrently
deploy_postgresql() { ... }
deploy_minio() { ... }
deploy_redis() { ... }

# Run in parallel
deploy_postgresql & deploy_minio & deploy_redis &
wait
```

### Resource Management

```bash
# Check available resources before deployment
AVAILABLE_CPU=$(kubectl get nodes -o jsonpath='{.items[0].status.capacity.cpu}')
AVAILABLE_MEM=$(kubectl get nodes -o jsonpath='{.items[0].status.capacity.memory}')

if [ "$AVAILABLE_CPU" -lt 8 ]; then
    log_error "Insufficient CPU. Need at least 8 cores."
    exit 1
fi
```

## 🔗 Integration Points

### CI/CD Integration

Scripts are designed for CI/CD pipelines:

```yaml
# GitHub Actions example
- name: Deploy Infrastructure
  run: |
    ./scripts/setup_phase1.sh
    ./scripts/deploy_phase1.sh

- name: Deploy ML Platform
  run: |
    ./scripts/setup_phase2.sh
    ./scripts/deploy_phase2.sh
```

### Configuration Management

Scripts use environment variables for configuration:

```bash
# Environment-based configuration
export MINIKUBE_CPUS=${MINIKUBE_CPUS:-8}
export MINIKUBE_MEMORY=${MINIKUBE_MEMORY:-32g}
export NAMESPACE=${NAMESPACE:-fraud-infra}
```

## Documentation

### Script Help

```bash
# Add help function to scripts
show_help() {
    cat << EOF
Usage: $0 [OPTIONS]

Deploy fraud detection infrastructure phase 1.

Options:
    -h, --help          Show this help message
    -n, --namespace     Kubernetes namespace (default: fraud-infra)
    -d, --dry-run       Show what would be done without executing
    -v, --verbose       Enable verbose output

Examples:
    $0                          # Deploy with defaults
    $0 -n production           # Deploy to production namespace
    $0 --dry-run --verbose     # Show detailed dry run
EOF
}
```

### Related Documentation

- [Infrastructure Overview](../infra/README.md)
- [Helm Charts](../infra/helm/README.md)
- [Local Development Setup](../docs/local-setup.md)
- [Production Deployment](../docs/production-deployment.md)

These scripts provide a **reliable, automated** way to deploy and manage the entire MLOps platform, ensuring consistency across development, staging, and production environments.