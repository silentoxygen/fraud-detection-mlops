# Infrastructure as Code

This directory contains all infrastructure configurations for deploying the fraud detection MLOps platform on Kubernetes. Everything is defined as code for **reproducible**, **version-controlled**, and **automated** deployments.

## Directory Structure

```
infra/
├── helm/                # Helm charts for all services
├── manifests/          # Raw Kubernetes manifests
├── network-policies/   # Security policies
├── secrets/           # Encrypted secrets management
└── README.md          # This file
```

## Infrastructure Architecture

The platform runs on **Kubernetes** with these key components:

### Core Services
- **PostgreSQL**: Metadata storage for MLflow and Feast
- **MinIO**: S3-compatible object storage
- **Redis**: Feature store online storage
- **Prometheus + Grafana**: Monitoring stack
- **Loki**: Centralized logging

### ML Services
- **Kubeflow**: ML pipeline orchestration
- **MLflow**: Experiment tracking and model registry
- **Feast**: Feature store
- **KServe**: Model serving
- **Evidently AI**: Drift detection

### Security Layer
- **Network Policies**: Pod-to-pod traffic control
- **RBAC**: Role-based access control
- **Secrets**: Encrypted sensitive data
- **Service Mesh**: Istio integration

## Deployment Strategy

### Phased Deployment Approach

The deployment is organized into **9 phases** for controlled rollout:

| Phase | Component | Purpose |
|-------|-----------|---------|
| 1 | Core Infrastructure | K8s base, PostgreSQL, MinIO |
| 2 | Kubeflow | ML pipeline platform |
| 3 | MLflow | Experiment tracking |
| 4 | Feast | Feature store |
| 5 | Great Expectations | Data validation |
| 6 | Pipelines | ML workflows |
| 7 | CI/CD | GitHub Actions |
| 8 | Model Serving | KServe deployment |
| 9 | Monitoring | Prometheus, Grafana, Loki |

### Deployment Scripts

Located in `../scripts/`:
```bash
# Phase execution order
./scripts/setup_phase1.sh    # Prerequisites
./scripts/deploy_phase1.sh   # Core infra
./scripts/setup_phase2.sh    # Kubeflow setup
./scripts/deploy_phase2.sh   # Kubeflow install
# ... continues through phase 9
```

## Helm Charts

### Chart Organization

```
helm/
├── postgresql/          # Database for MLflow/Feast
├── minio/              # Object storage
├── prometheus/         # Monitoring
├── grafana/            # Dashboards
├── loki/               # Logging
├── kserve/             # Model serving
└── custom/             # Platform-specific charts
```

### Chart Values

Each chart includes production-ready configurations:

```yaml
# Example: postgresql/values.yaml
postgresql:
  image:
    tag: "13.7"
  auth:
    database: mlflow
    username: mlflow
  persistence:
    enabled: true
    size: 50Gi
  metrics:
    enabled: true
```

### Customizing Deployments

```bash
# Install with custom values
helm install postgresql ./infra/helm/postgresql \
  --values custom-values.yaml \
  --namespace fraud-infra
```

## Kubernetes Manifests

### Raw Manifests vs Helm

- **Helm**: Used for complex services with many configurations
- **Manifests**: Used for simple, static resources
- **Kustomize**: Used for environment-specific customizations

### Key Manifests

```yaml
# Namespace definitions
apiVersion: v1
kind: Namespace
metadata:
  name: fraud-infra
  labels:
    name: fraud-infra

# Service accounts with RBAC
apiVersion: v1
kind: ServiceAccount
metadata:
  name: mlflow-sa
  namespace: fraud-infra
```

## Security Configurations

### Network Policies

Located in `network-policies/`:
- **Namespace isolation**: Prevent cross-namespace traffic
- **Service segmentation**: Allow only necessary communications
- **External access control**: Restrict internet access

```yaml
# Example: fraud-infra-netpol.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: fraud-infra-policy
  namespace: fraud-infra
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: kubeflow
    - namespaceSelector:
        matchLabels:
          name: istio-system
```

### Secrets Management

Located in `secrets/`:
- **Database credentials**: PostgreSQL, Redis
- **API keys**: MinIO, MLflow
- **TLS certificates**: Service encryption
- **Service account tokens**: K8s authentication

```yaml
# Example: secrets.yaml
apiVersion: v1
kind: Secret
metadata:
  name: mlflow-secret
  namespace: fraud-infra
type: Opaque
data:
  database-password: <base64-encoded>
  minio-access-key: <base64-encoded>
```

## Monitoring & Observability

### Prometheus Configuration

```yaml
# ServiceMonitor for MLflow
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: mlflow-monitor
  namespace: fraud-infra
spec:
  selector:
    matchLabels:
      app: mlflow
  endpoints:
  - port: http
    path: /metrics
```

### Grafana Dashboards

Pre-configured dashboards for:
- **Kubernetes Cluster**: Node and pod metrics
- **PostgreSQL**: Database performance
- **MinIO**: Storage utilization
- **MLflow**: Experiment tracking
- **KServe**: Model serving metrics
- **Fraud Detection**: Custom ML metrics

### Loki Logging

Centralized logging configuration:
```yaml
# Promtail config for log collection
scrape_configs:
  - job_name: kubernetes-pods
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_label_app]
        target_label: app
```

## Scaling & High Availability

### Resource Management

```yaml
# Production-ready resource limits
resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "1000m"
```

### Auto-scaling

```yaml
# HPA for KServe
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: fraud-model-hpa
spec:
  scaleTargetRef:
    apiVersion: serving.kserve.io/v1beta1
    kind: InferenceService
    name: fraud-model
  minReplicas: 1
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

### Pod Disruption Budgets

```yaml
# Ensure availability during updates
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: fraud-model-pdb
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: fraud-model
```

## 🔧 Operations & Maintenance

### Backup Strategies

- **PostgreSQL**: Automated backups with pg_dump
- **MinIO**: Cross-region replication
- **MLflow Models**: Versioned storage with DVC
- **Kubernetes**: etcd backups

### Disaster Recovery

- **Multi-zone deployment**: Spread across availability zones
- **Automated failover**: Service mesh traffic shifting
- **Data replication**: Cross-region data sync

### Cost Optimization

- **Spot instances**: For non-critical workloads
- **Auto-scaling**: Scale down during low usage
- **Storage classes**: Use appropriate storage tiers

## Testing Infrastructure

### Pre-deployment Validation

```bash
# Dry-run deployments
helm install --dry-run postgresql ./infra/helm/postgresql

# Validate manifests
kubectl apply --dry-run=client -f manifests/

# Test network policies
kubectl run test-pod --image=busybox --rm -it -- sh
```

### Integration Testing

- **Service connectivity**: Test all service-to-service communication
- **Data pipelines**: End-to-end data flow validation
- **Security policies**: Verify network policies work as expected

## Infrastructure Documentation

### Deployment Guides
- [Local Development Setup](../docs/local-setup.md)
- [Production Deployment](../docs/production-deployment.md)
- [Troubleshooting Guide](../docs/infrastructure-troubleshooting.md)

### Best Practices
- [Kubernetes Security](../docs/k8s-security.md)
- [Monitoring Best Practices](../docs/monitoring-best-practices.md)
- [Cost Optimization](../docs/cost-optimization.md)

## Infrastructure as Code Principles

### Version Control
- All infrastructure changes are version controlled
- Git history provides audit trail
- Rollbacks possible via git revert

### Declarative Configuration
- Desired state defined in YAML
- Kubernetes reconciles actual vs desired state
- No imperative commands in production

### GitOps Workflow
```bash
# Infrastructure changes via PR
git checkout -b feature/new-infrastructure
# Make changes
git commit -m "Add new monitoring configuration"
git push origin feature/new-infrastructure
# Create PR, review, merge
# ArgoCD automatically deploys changes
```

## Emergency Procedures

### Service Outages
1. Check service status: `kubectl get pods -n fraud-infra`
2. Review logs: `kubectl logs -n fraud-infra deployment/service-name`
3. Check monitoring: Access Grafana dashboards
4. Scale services: `kubectl scale deployment service-name --replicas=2`

### Data Recovery
1. Identify affected service
2. Restore from backup
3. Verify data integrity
4. Update monitoring alerts

## Performance Monitoring

### Key Metrics to Monitor
- **Cluster Health**: Node CPU/memory usage
- **Service Performance**: Response times, error rates
- **Storage**: Disk usage, I/O performance
- **Network**: Bandwidth, latency, packet loss

### Alerting Rules
```yaml
# Example PrometheusRule
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: fraud-platform-alerts
spec:
  groups:
  - name: fraud.alerts
    rules:
    - alert: HighErrorRate
      expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
      for: 5m
      labels:
        severity: critical
```

This infrastructure setup provides a **production-ready foundation** for ML workloads with enterprise-grade reliability, security, and observability.