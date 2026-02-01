# 🐙 Helm Charts

This directory contains **Helm charts** for deploying all services in the fraud detection MLOps platform. Helm provides **templated**, **versioned**, and **reusable** Kubernetes package management.

## Chart Structure

```
helm/
├── docker-registry/    # Docker image registry
├── feast/             # Feature store
├── grafana/           # Visualization dashboards
├── kserve/            # Model serving
├── loki/              # Log aggregation
├── minio/             # Object storage
├── mlflow/            # Experiment tracking
├── postgresql/        # Database
├── prometheus/        # Metrics collection
└── README.md         # This file
```

## Chart Organization

### Standard Chart Structure

Each chart follows Helm best practices:

```
chart-name/
├── Chart.yaml          # Chart metadata and dependencies
├── values.yaml         # Default configuration values
├── templates/          # Kubernetes manifest templates
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── configmap.yaml
│   └── _helpers.tpl
└── README.md          # Chart-specific documentation
```

### Chart.yaml Structure

```yaml
apiVersion: v2
name: mlflow
description: MLflow experiment tracking server
type: application
version: 0.1.0
appVersion: "2.8.1"
dependencies:
  - name: postgresql
    version: "12.x.x"
    repository: "https://charts.bitnami.com/bitnami"
    condition: postgresql.enabled
```

## Service Charts

### 1. **PostgreSQL** (`postgresql/`)
**Purpose**: Database for MLflow metadata and Feast feature registry

**Key Features**:
- Persistent storage with PVC
- Metrics collection enabled
- Backup configuration
- Connection pooling

**Configuration**:
```yaml
postgresql:
  auth:
    database: mlflow
    username: mlflow
  persistence:
    enabled: true
    size: 50Gi
  metrics:
    enabled: true
    serviceMonitor:
      enabled: true
```

### 2. **MinIO** (`minio/`)
**Purpose**: S3-compatible object storage for datasets, models, and artifacts

**Key Features**:
- S3 API compatibility
- Multi-tenant support
- Versioning enabled
- TLS encryption

**Configuration**:
```yaml
minio:
  mode: standalone
  persistence:
    enabled: true
    size: 100Gi
  ingress:
    enabled: true
    hosts:
      - minio.fraud-infra.local
```

### 3. **MLflow** (`mlflow/`)
**Purpose**: Experiment tracking and model registry

**Key Features**:
- PostgreSQL backend
- MinIO artifact storage
- UI for experiment management
- REST API for automation

**Configuration**:
```yaml
mlflow:
  backendStore:
    database: postgresql://mlflow:password@postgresql:5432/mlflow
  defaultArtifactRoot: s3://mlflow-artifacts/
  extraEnvVars:
    - name: AWS_ACCESS_KEY_ID
      valueFrom:
        secretKeyRef:
          name: minio-secret
          key: accesskey
```

### 4. **Feast** (`feast/`)
**Purpose**: Feature store for ML features

**Key Features**:
- Online/offline feature serving
- PostgreSQL registry
- Redis online store
- Feast UI for feature exploration

**Configuration**:
```yaml
feast:
  postgresql:
    enabled: true
  redis:
    enabled: true
  core:
    enabled: true
  onlineServing:
    enabled: true
```

### 5. **KServe** (`kserve/`)
**Purpose**: Model serving with auto-scaling and canary deployments

**Key Features**:
- Multi-framework support (sklearn, TensorFlow, PyTorch)
- Auto-scaling based on traffic
- Canary deployments
- Istio integration

**Configuration**:
```yaml
kserve:
  controller:
    deploymentMode: "Serverless"
  istiod:
    enabled: true
  knative:
    serving:
      enabled: true
```

### 6. **Prometheus** (`prometheus/`)
**Purpose**: Metrics collection and alerting

**Key Features**:
- Service discovery
- Custom ML metrics
- Alert manager integration
- Long-term storage

**Configuration**:
```yaml
prometheus:
  server:
    persistentVolume:
      enabled: true
      size: 50Gi
  serviceMonitors: []
  ruleSelector: {}
```

### 7. **Grafana** (`grafana/`)
**Purpose**: Visualization and dashboards

**Key Features**:
- Pre-configured ML dashboards
- Prometheus data source
- Alert integration
- User management

**Configuration**:
```yaml
grafana:
  adminPassword: "admin"
  persistence:
    enabled: true
  datasources:
    prometheus:
      url: http://prometheus-server
  dashboards:
    fraud-detection:
      enabled: true
```

### 8. **Loki** (`loki/`)
**Purpose**: Log aggregation and querying

**Key Features**:
- Kubernetes log collection
- Promtail log shipping
- Grafana integration
- LogQL query language

**Configuration**:
```yaml
loki:
  persistence:
    enabled: true
    size: 50Gi
  serviceMonitor:
    enabled: true
```

### 9. **Docker Registry** (`docker-registry/`)
**Purpose**: Private container registry

**Key Features**:
- Image storage and distribution
- Access control
- Vulnerability scanning
- Garbage collection

**Configuration**:
```yaml
docker-registry:
  persistence:
    enabled: true
    size: 100Gi
  secrets:
    htpasswd: <generated>
```

## Chart Deployment

### Installing Charts

```bash
# Install individual chart
helm install mlflow ./infra/helm/mlflow \
  --namespace fraud-infra \
  --create-namespace

# Install with custom values
helm install mlflow ./infra/helm/mlflow \
  --values custom-values.yaml

# Dry run to validate
helm install mlflow ./infra/helm/mlflow --dry-run
```

### Chart Dependencies

Some charts depend on others:

```yaml
# MLflow depends on PostgreSQL
dependencies:
  - name: postgresql
    version: "12.x.x"
    repository: "https://charts.bitnami.com/bitnami"
    condition: postgresql.enabled
```

### Upgrading Charts

```bash
# Upgrade existing release
helm upgrade mlflow ./infra/helm/mlflow

# Check release status
helm status mlflow -n fraud-infra

# Rollback if needed
helm rollback mlflow 1 -n fraud-infra
```

## Chart Development

### Creating New Charts

```bash
# Create new chart
helm create my-chart

# Template structure
my-chart/
├── Chart.yaml
├── values.yaml
├── templates/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── _helpers.tpl
└── README.md
```

### Template Functions

```yaml
# _helpers.tpl - Common template functions
{{- define "mlflow.fullname" -}}
{{- printf "%s-%s" .Release.Name .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}

# Usage in templates
name: {{ include "mlflow.fullname" . }}
```

### Values Schema

```yaml
# values.yaml with schema validation
global:
  imageRegistry: ""
  imagePullSecrets: []

mlflow:
  image:
    registry: docker.io
    repository: ghcr.io/mlflow/mlflow
    tag: "2.8.1"
  service:
    type: ClusterIP
    port: 5000
```

## Chart Testing

### Unit Tests

```bash
# Test chart rendering
helm template mlflow ./infra/helm/mlflow

# Validate Kubernetes manifests
helm template mlflow ./infra/helm/mlflow | kubectl apply --dry-run=client -f -
```

### Integration Tests

```bash
# Install chart in test namespace
helm install test-mlflow ./infra/helm/mlflow -n test

# Run tests
helm test test-mlflow -n test

# Cleanup
helm uninstall test-mlflow -n test
```

## Security Considerations

### Image Security

```yaml
# Use specific image versions
image:
  registry: docker.io
  repository: secure/mlflow
  tag: "2.8.1"  # Never use 'latest'
  pullPolicy: IfNotPresent
```

### RBAC Configuration

```yaml
# Service account with minimal permissions
serviceAccount:
  create: true
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::123456789:role/mlflow-role
```

### Network Policies

```yaml
# Restrict network access
networkPolicy:
  enabled: true
  allowedIngressPods:
    - mlflow
```

## Chart Maintenance

### Version Management

```yaml
# Semantic versioning
version: 1.2.3  # Chart version
appVersion: "2.8.1"  # Application version
```

### Dependency Updates

```bash
# Update chart dependencies
helm dependency update ./infra/helm/mlflow

# Check for outdated dependencies
helm dependency list ./infra/helm/mlflow
```

### Chart Repository

```bash
# Package chart
helm package ./infra/helm/mlflow

# Serve local repository
helm serve

# Add to repository
helm repo add fraud-charts http://localhost:8879
```

## Troubleshooting Charts

### Common Issues

1. **Template Rendering Errors**
   ```bash
   helm template mlflow ./infra/helm/mlflow --debug
   ```

2. **Resource Conflicts**
   ```bash
   kubectl get all -n fraud-infra
   helm list -n fraud-infra
   ```

3. **Dependency Issues**
   ```bash
   helm dependency list ./infra/helm/mlflow
   helm dependency update ./infra/helm/mlflow
   ```

### Debug Commands

```bash
# Check release history
helm history mlflow -n fraud-infra

# Get release manifest
helm get manifest mlflow -n fraud-infra

# Get release values
helm get values mlflow -n fraud-infra
```

## Chart Documentation

### Best Practices
- [Helm Chart Best Practices](https://helm.sh/docs/chart_best_practices/)
- [Kubernetes Resource Limits](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Security Context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/)

### Related Documentation
- [Infrastructure Overview](../README.md)
- [Deployment Scripts](../../scripts/README.md)
- [Production Deployment](../../docs/production-deployment.md)

These Helm charts provide a **production-ready**, **maintainable**, and **scalable** way to deploy the entire MLOps platform with a single command while maintaining fine-grained control over each service.