#!/bin/bash

# Deploy script for Phase 4: Feature Store (Feast)

set -e

echo "Deploying Phase 4: Feast Feature Store..."

# Add Feast Helm repo
helm repo add feast-dev https://feast-dev.github.io/helm-charts
helm repo update

# Deploy Feast
helm upgrade --install feast feast-dev/feast -f infra/helm/feast/values.yaml -n fraud-infra

# Deploy Redis for online store (if not already)
helm repo add bitnami https://charts.bitnami.com/bitnami
helm upgrade --install redis bitnami/redis -n fraud-infra \
  --set auth.enabled=false \
  --set architecture=standalone

# Apply materialization CronJob
kubectl apply -f features/feast/jobs/materialization-cronjob.yaml

# Wait for deployments
kubectl wait --for=condition=available --timeout=300s deployment/feast-feature-server -n fraud-infra
kubectl wait --for=condition=available --timeout=300s deployment/redis-master -n fraud-infra

echo "Phase 4 deployment complete."
echo "Feast UI: kubectl port-forward svc/feast-feature-server 6566:6566 -n fraud-infra"