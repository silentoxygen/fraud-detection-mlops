#!/bin/bash

# Deploy script for Phase 3: Experiment Tracking & Model Registry (MLflow)

set -e

echo "Deploying Phase 3: MLflow..."

# Add MLflow Helm repo if not present
helm repo add community-charts https://community-charts.github.io/helm-charts
helm repo update

# Deploy MLflow
helm upgrade --install mlflow community-charts/mlflow -f infra/helm/mlflow/values.yaml -n fraud-infra

# Wait for deployment
kubectl wait --for=condition=available --timeout=300s deployment/mlflow -n fraud-infra

echo "Phase 3 deployment complete."
echo "Access MLflow UI: kubectl port-forward svc/mlflow 5000:5000 -n fraud-infra"