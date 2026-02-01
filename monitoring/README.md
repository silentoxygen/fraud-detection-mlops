# Monitoring & Observability

This directory contains **monitoring configurations** for the fraud detection MLOps platform, providing comprehensive observability across infrastructure, applications, and ML models.

## Directory Structure

```
monitoring/
├── prometheus/          # Metrics collection and alerting
├── grafana/            # Dashboards and visualization
└── README.md           # This file
```

## Monitoring Architecture

### Three Pillars of Observability

1. **Metrics** (Prometheus): Quantitative measurements
2. **Logs** (Loki): Qualitative event data
3. **Traces** (Jaeger): Request flow visualization

### Service Integration

- **Infrastructure**: Node, pod, and cluster metrics
- **Applications**: Custom business and performance metrics
- **ML Models**: Prediction quality, drift detection, latency
- **Pipelines**: Execution status, duration, success rates

## Prometheus Configuration

### Core Components

**Prometheus Server**: Metrics collection and storage
**Alertmanager**: Alert routing and notification
**ServiceMonitors**: Automatic service discovery
**Rules**: Alerting and recording rules

### Key Metrics

#### Infrastructure Metrics
```prometheus
# Node CPU usage
100 - (avg by (instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

# Pod memory usage
container_memory_usage_bytes{pod=~"$pod", container=~"$container"}

# Network I/O
rate(container_network_receive_bytes_total[5m])
```

#### Application Metrics
```prometheus
# HTTP request rate
rate(http_requests_total{job="$job"}[5m])

# Error rate
rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m])

# Response time percentiles
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))
```

#### ML-Specific Metrics
```prometheus
# Model inference latency
histogram_quantile(0.95, rate(kserve_request_duration_seconds_bucket[5m]))

# Prediction drift score
drift_prediction_score{model="fraud-detection"}

# Data quality score
data_quality_score{dataset="transactions"}

# Retraining triggers
retraining_triggered_total{model="fraud-detection"}
```

## Grafana Dashboards

### Dashboard Categories

#### 1. **Kubernetes Cluster** (`k8s-cluster.json`)
- Node resource usage (CPU, memory, disk)
- Pod status and restarts
- Network traffic and errors
- Cluster capacity planning

#### 2. **PostgreSQL Database** (`postgresql.json`)
- Connection count and pool usage
- Query performance and slow queries
- Database size and growth trends
- Replication lag (if applicable)

#### 3. **MinIO Object Storage** (`minio.json`)
- Bucket usage and growth
- Request rates (GET, PUT, DELETE)
- Error rates and latency
- Data transfer volumes

#### 4. **Fraud Detection ML** (`fraud-ml-monitoring.json`)
- Model inference latency and throughput
- Prediction accuracy trends
- Data drift scores over time
- Feature importance changes
- A/B testing results

#### 5. **KServe Model Serving** (`kserve.json`)
- Inference request rates
- Model version performance comparison
- Auto-scaling behavior
- Canary deployment traffic splits

### Custom Panels

**ML Model Performance Panel**:
```json
{
  "title": "Model AUC Over Time",
  "type": "graph",
  "targets": [{
    "expr": "model_auc{model=\"fraud-detection\"}",
    "legendFormat": "AUC Score"
  }]
}
```

**Drift Detection Panel**:
```json
{
  "title": "Data Drift Score",
  "type": "stat",
  "targets": [{
    "expr": "drift_data_score",
    "thresholds": {
      "mode": "absolute",
      "steps": [
        {"color": "green", "value": null},
        {"color": "orange", "value": 0.1},
        {"color": "red", "value": 0.2}
      ]
    }
  }]
}
```

## Alerting Strategy

### Alert Categories

#### Critical Alerts (Page immediately)
- **Service Down**: Core services unavailable
- **High Error Rate**: >5% error rate for 5 minutes
- **Resource Exhaustion**: >90% CPU/memory usage
- **Data Pipeline Failure**: Pipeline hasn't succeeded in 1 hour

#### Warning Alerts (Monitor closely)
- **Performance Degradation**: Latency >200ms for 10 minutes
- **Storage Growth**: Disk usage >80%
- **Model Drift**: Drift score >0.15
- **Low Resource Availability**: <20% free capacity

#### Info Alerts (Track trends)
- **Version Updates**: New model versions deployed
- **Resource Trends**: Usage pattern changes
- **Maintenance Windows**: Scheduled maintenance notifications

### Alert Rules

```yaml
# Example alert rule
groups:
- name: fraud-platform
  rules:
  - alert: HighInferenceLatency
    expr: histogram_quantile(0.95, rate(kserve_request_duration_seconds_bucket[5m])) > 0.2
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High inference latency detected"
      description: "95th percentile latency is {{ $value }}s for the last 5 minutes"

  - alert: ModelDriftDetected
    expr: drift_data_score > 0.15
    for: 10m
    labels:
      severity: warning
    annotations:
      summary: "Data drift detected"
      description: "Data drift score is {{ $value }}, consider retraining model"
```

## Log Aggregation (Loki)

### Log Sources

- **Application Logs**: Structured logs from all services
- **Kubernetes Logs**: Pod logs, events, audit logs
- **Infrastructure Logs**: Node logs, system events
- **ML Pipeline Logs**: Training and inference logs

### LogQL Queries

```logql
# Error logs from MLflow
{app="mlflow"} |= "ERROR"

# Slow queries in PostgreSQL
{app="postgresql"} |~ "duration: [0-9]{3,}ms"

# Pipeline execution logs
{app="kubeflow"} | json | execution_state="Failed"
```

### Log Labels

Standard labels for log filtering:
- `app`: Service name (mlflow, feast, kserve)
- `namespace`: Kubernetes namespace
- `pod`: Pod name
- `container`: Container name
- `level`: Log level (INFO, WARN, ERROR)

## Custom Metrics

### ML Model Metrics

```python
# From pipelines/components/drift_detection.py
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway

def export_drift_metrics(drift_score, model_name):
    registry = CollectorRegistry()

    # Data drift gauge
    drift_gauge = Gauge(
        'drift_data_score',
        'Data drift score (0-1)',
        ['model'],
        registry=registry
    )
    drift_gauge.labels(model=model_name).set(drift_score)

    # Push to Prometheus
    push_to_gateway(
        prometheus_gateway,
        job='drift-detection',
        registry=registry
    )
```

### Business Metrics

```python
# Custom business metrics
fraud_detected_total = Counter(
    'fraud_detected_total',
    'Total fraudulent transactions detected',
    ['model_version', 'severity']
)

false_positive_total = Counter(
    'false_positive_total',
    'Total false positive alerts',
    ['model_version']
)
```

## Monitoring Deployment

### Installation Order

1. **Prometheus**: Core metrics collection
2. **Grafana**: Dashboard visualization
3. **Loki**: Log aggregation
4. **Alertmanager**: Alert routing
5. **ServiceMonitors**: Service discovery

### Configuration Validation

```bash
# Validate Prometheus configuration
promtool check config prometheus.yml

# Test alert rules
promtool check rules alert_rules.yml

# Check Grafana dashboards
curl -X GET http://grafana:3000/api/dashboards
```

## Performance Optimization

###q Prometheus Optimization

- **Scrape Intervals**: Adjust based on metric importance
- **Retention**: Configure appropriate data retention
- **Federation**: Scale horizontally for large deployments
- **Remote Write**: Offload metrics to long-term storage

### Grafana Optimization

- **Dashboard Caching**: Cache frequently accessed dashboards
- **Query Optimization**: Use appropriate time ranges
- **Panel Limits**: Limit data points for performance
- **Template Variables**: Reduce query complexity

## Troubleshooting

### Common Issues

1. **Missing Metrics**
   ```bash
   # Check service discovery
   kubectl get servicemonitors -n monitoring

   # Verify targets
   kubectl port-forward svc/prometheus 9090 -n monitoring
   # Visit http://localhost:9090/targets
   ```

2. **High Cardinality**
   ```bash
   # Check metric labels
   kubectl port-forward svc/prometheus 9090 -n monitoring
   # Visit http://localhost:9090/graph and query 'count by (__name__) ({__name__=~".+"})'
   ```

3. **Alert Fatigue**
   - Review and tune alert thresholds
   - Implement alert grouping
   - Use alert dependencies

### Debug Commands

```bash
# Check Prometheus health
kubectl exec -n monitoring prometheus-0 -- wget -qO- http://localhost:9090/-/healthy

# Query metrics
kubectl exec -n monitoring prometheus-0 -- promtool query instant http://localhost:9090 'up'

# Check Grafana logs
kubectl logs -n monitoring deployment/grafana

# Test Loki queries
kubectl exec -n monitoring loki-0 -- logcli query '{app="mlflow"}' --limit=10
```

## Monitoring as Code

### Infrastructure as Code

All monitoring configuration is version controlled:

```bash
monitoring/
├── prometheus/
│   ├── prometheus.yml          # Main configuration
│   ├── alert_rules.yml         # Alert definitions
│   └── servicemonitors/        # Service discovery
├── grafana/
│   ├── dashboards/             # Dashboard JSON files
│   ├── datasources/            # Data source configs
│   └── provisioning/           # Auto-provisioning
└── loki/
    ├── loki.yml               # Loki configuration
    └── promtail.yml           # Log collection
```

### GitOps Integration

- **Automated Deployment**: ArgoCD deploys monitoring changes
- **Configuration Validation**: CI checks configuration syntax
- **Change Tracking**: Git history for all monitoring changes

## Best Practices

### Alert Design
1. **Actionable**: Alerts should require human action
2. **Informative**: Include context and impact
3. **Non-flapping**: Avoid alert storms
4. **Escalating**: Start with warnings, escalate to critical

### Dashboard Design
1. **User-focused**: Design for different personas (dev, ops, business)
2. **Performance**: Optimize query performance
3. **Consistency**: Use standard colors and layouts
4. **Documentation**: Include dashboard descriptions and usage

### Metric Collection
1. **Standardization**: Use consistent metric names and labels
2. **Aggregation**: Collect at appropriate granularity
3. **Retention**: Balance storage costs with data needs
4. **Security**: Ensure metrics don't leak sensitive data

## 🔗 Related Documentation

- [Infrastructure Overview](../infra/README.md)
- [Grafana Documentation](https://grafana.com/docs/)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Loki Documentation](https://grafana.com/docs/loki/)

This monitoring setup provides **enterprise-grade observability** for the MLOps platform, enabling proactive issue detection, performance optimization, and reliable operations.