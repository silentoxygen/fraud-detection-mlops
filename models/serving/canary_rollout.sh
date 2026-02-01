#!/bin/bash

# Rollout script for canary deployment

set -e

MODEL_URI=$1
CANARY_PERCENT=$2

if [ -z "$MODEL_URI" ] || [ -z "$CANARY_PERCENT" ]; then
  echo "Usage: $0 <model_uri> <canary_percent>"
  exit 1
fi

# Update InferenceService with new model
kubectl patch inferenceservice fraud-model -n fraud-infra --type merge -p "
{
  \"spec\": {
    \"predictor\": {
      \"canaryTrafficPercent\": $CANARY_PERCENT,
      \"canary\": {
        \"model\": {
          \"storageUri\": \"$MODEL_URI\"
        }
      }
    }
  }
}"

echo "Canary rollout initiated: $CANARY_PERCENT% traffic to $MODEL_URI"

# Monitor rollout
kubectl get inferenceservice fraud-model -n fraud-infra -w