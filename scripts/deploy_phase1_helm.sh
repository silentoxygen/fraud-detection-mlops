#!/bin/bash

# Deploy with Helm
# Assumes Helm repos added: 
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo add minio https://charts.min.io/
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo add stable https://charts.helm.sh/stable

set -e

echo "Deploying with Helm..."

kubectl create namespace fraud-infra

# Apply secrets first
kubectl apply -f infra/manifests/secrets.yaml

# PostgreSQL
helm upgrade --install postgresql bitnami/postgresql -f infra/helm/postgresql/values.yaml -n fraud-infra

# MinIO
helm upgrade --install minio minio/minio -f infra/helm/minio/values.yaml -n fraud-infra

# Prometheus
helm upgrade --install prometheus prometheus-community/prometheus -f infra/helm/prometheus/values.yaml -n fraud-infra

# Grafana
helm upgrade --install grafana grafana/grafana -f infra/helm/grafana/values.yaml -n fraud-infra

# Docker Registry
helm upgrade --install docker-registry stable/docker-registry -f infra/helm/docker-registry/values.yaml -n fraud-infra

echo "Helm deployment complete."