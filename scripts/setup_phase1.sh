#!/bin/bash

# Setup script for Phase 1: Base Kubernetes Platform
# This script installs Minikube, Helm, kubectl, and sets up a local Docker registry.

set -e

echo "Starting Phase 1 setup..."

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
  echo "This script is designed for macOS. Please adapt for other OS."
  exit 1
fi

# Install Homebrew if not present
if ! command -v brew &> /dev/null; then
  echo "Installing Homebrew..."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Install kubectl
if ! command -v kubectl &> /dev/null; then
  echo "Installing kubectl..."
  brew install kubectl
fi

# Install Minikube
if ! command -v minikube &> /dev/null; then
  echo "Installing Minikube..."
  brew install minikube
fi

# Install Helm
if ! command -v helm &> /dev/null; then
  echo "Installing Helm..."
  brew install helm
fi

# Install Docker if not present (Minikube uses Docker driver)
if ! command -v docker &> /dev/null; then
  echo "Installing Docker Desktop..."
  brew install --cask docker
  echo "Please start Docker Desktop manually."
fi

# Start Minikube with recommended resources
echo "Starting Minikube with 8 CPUs and 32GB RAM..."
minikube start --cpus=8 --memory=32g --driver=docker

# Enable ingress
minikube addons enable ingress

# Set up local Docker registry
echo "Setting up local Docker registry..."
kubectl apply -f infra/manifests/docker-registry.yaml

# Wait for registry to be ready
kubectl wait --for=condition=available --timeout=300s deployment/docker-registry -n kube-system

echo "Phase 1 setup complete. Minikube is running with local registry."
echo "To deploy services, run: kubectl apply -f infra/manifests/"