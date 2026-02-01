#!/bin/bash

# Phase 9: Monitoring & Drift Detection
# Deploy Prometheus metrics, Grafana dashboards, Evidently AI drift detection

set -e

echo "=== Phase 9: Monitoring & Drift Detection ==="

# Update Prometheus with KServe ServiceMonitor
echo "Updating Prometheus configuration..."
helm upgrade prometheus prometheus-community/prometheus \
  -f infra/helm/prometheus/values.yaml \
  --namespace fraud-infra

# Update Grafana with new dashboards
echo "Updating Grafana with monitoring dashboards..."
helm upgrade grafana stable/grafana \
  -f infra/helm/grafana/values.yaml \
  --namespace fraud-infra

# Deploy monitoring pipeline
echo "Compiling and uploading monitoring pipeline..."
python pipelines/pipelines/fraud_monitoring_pipeline.py

# Upload to Kubeflow
kubectl apply -f fraud_monitoring_pipeline.yaml -n fraud-infra

echo "Phase 9 deployment complete!"
echo "Monitoring pipeline: fraud_monitoring_pipeline.yaml"
echo "Grafana dashboards available at: http://grafana.fraud-infra.svc.cluster.local:3000"
echo "Prometheus metrics available at: http://prometheus.fraud-infra.svc.cluster.local:9090"