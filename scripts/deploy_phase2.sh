#!/bin/bash

# Deploy script for Phase 2: Kubeflow Core
# Applies Kustomize overlays, sets up RBAC and profiles.

set -e

echo "Deploying Phase 2: Kubeflow Core..."

# Assume Minikube for now; change to production overlay as needed
OVERLAY="minikube"

# Apply Kubeflow manifests
kustomize build kubeflow/manifests/overlays/$OVERLAY | kubectl apply -f -

# Wait for key components
kubectl wait --for=condition=available --timeout=600s deployment/centraldashboard -n kubeflow
kubectl wait --for=condition=available --timeout=600s deployment/jupyter-web-app -n kubeflow
kubectl wait --for=condition=available --timeout=600s deployment/katib-controller -n kubeflow
kubectl wait --for=condition=available --timeout=600s deployment/ml-pipeline -n kubeflow

# Apply RBAC
kubectl apply -f kubeflow/rbac/cluster-admin.yaml
kubectl apply -f kubeflow/rbac/namespace-roles.yaml
kubectl apply -f kubeflow/rbac/profiles.yaml

# Create team namespaces
kubectl apply -f kubeflow/rbac/namespace-roles.yaml  # Includes namespaces

echo "Phase 2 deployment complete."
echo "Access Kubeflow UI: kubectl port-forward svc/istio-ingressgateway -n istio-system 8080:80"
echo "Profiles created for multi-tenancy."