#!/bin/bash

# Setup script for Phase 2: Kubeflow Core
# Clones Kubeflow manifests, installs Kustomize, prepares for deployment.

set -e

echo "Setting up Phase 2: Kubeflow Core..."

# Install Kustomize if not present
if ! command -v kustomize &> /dev/null; then
  echo "Installing Kustomize..."
  curl -s "https://raw.githubusercontent.com/kubernetes-sigs/kustomize/master/hack/install_kustomize.sh" | bash
  sudo mv kustomize /usr/local/bin/
fi

# Clone Kubeflow manifests if not present
if [ ! -d "kubeflow/manifests" ]; then
  echo "Cloning Kubeflow manifests..."
  git clone https://github.com/kubeflow/manifests.git kubeflow/manifests --depth 1
else
  echo "Kubeflow manifests already cloned."
fi

# Copy our custom base and overlays
cp -r kubeflow/manifests/base/* kubeflow/manifests/base/  # Assuming we have custom base
# Note: In practice, customize the cloned manifests

echo "Phase 2 setup complete. Run deploy_phase2.sh to deploy."