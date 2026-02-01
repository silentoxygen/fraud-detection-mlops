#!/bin/bash

# Deploy script for Phase 8: Model Serving (KServe)

set -e

echo "Deploying Phase 8: KServe Model Serving..."

# Add KServe Helm repo
helm repo add kserve https://kserve.github.io/kserve
helm repo update

# Install KServe
helm upgrade --install kserve kserve/kserve -f infra/helm/kserve/values.yaml -n kserve-system --create-namespace

# Wait for KServe
kubectl wait --for=condition=available --timeout=600s deployment/kserve-controller-manager -n kserve-system

# Deploy InferenceService
kubectl apply -f models/serving/inferenceservice.yaml

# Deploy HPA
kubectl apply -f models/serving/hpa.yaml

echo "Phase 8 deployment complete."
echo "Model endpoint: kubectl get inferenceservice -n fraud-infra"