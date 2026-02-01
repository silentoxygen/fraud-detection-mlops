#!/bin/bash

# Phase 1: Base Kubernetes Platform
# Deploy infrastructure services using Helm

set -e

echo "=== Phase 1: Base Kubernetes Platform ==="

# Create namespace
kubectl create namespace fraud-infra --dry-run=client -o yaml | kubectl apply -f -

# Deploy PostgreSQL
echo "Deploying PostgreSQL..."
helm upgrade --install postgresql bitnami/postgresql \
  -f infra/helm/postgresql/values.yaml \
  --namespace fraud-infra \
  --wait

# Deploy MinIO
echo "Deploying MinIO..."
helm upgrade --install minio minio/minio \
  -f infra/helm/minio/values.yaml \
  --namespace fraud-infra \
  --wait

# Deploy Prometheus
echo "Deploying Prometheus..."
helm upgrade --install prometheus prometheus-community/prometheus \
  -f infra/helm/prometheus/values.yaml \
  --namespace fraud-infra \
  --wait

# Deploy Grafana
echo "Deploying Grafana..."
helm upgrade --install grafana stable/grafana \
  -f infra/helm/grafana/values.yaml \
  --namespace fraud-infra \
  --wait

# Deploy Loki
echo "Deploying Loki..."
helm upgrade --install loki grafana/loki \
  -f infra/helm/loki/values.yaml \
  --namespace fraud-infra \
  --wait

# Apply network policies
echo "Applying network policies..."
kubectl apply -f infra/network-policies/

# Apply secrets
echo "Applying secrets..."
kubectl apply -f infra/secrets/

echo "Phase 1 deployment complete!"
echo "Services:"
echo "PostgreSQL: kubectl port-forward svc/postgresql 5432:5432 -n fraud-infra"
echo "MinIO: kubectl port-forward svc/minio 9000:9000 -n fraud-infra"
echo "Prometheus: kubectl port-forward svc/prometheus-server 9090:9090 -n fraud-infra"
echo "Grafana: kubectl port-forward svc/grafana 3000:3000 -n fraud-infra"
echo "Loki: kubectl port-forward svc/loki 3100:3100 -n fraud-infra"