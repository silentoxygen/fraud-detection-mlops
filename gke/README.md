# Complete GKE Deployment Guide: Fraud Detection MLOps Platform

This guide provides a **comprehensive, step-by-step** walkthrough for deploying the fraud detection MLOps platform on Google Kubernetes Engine (GKE). Follow each step carefully to ensure a successful deployment.

## Prerequisites

### Required Tools & Accounts

**Google Cloud Setup:**
- Google Cloud Platform account with billing enabled
- `gcloud` CLI installed and configured
- Sufficient GCP quotas for GKE clusters
- GCP project with required APIs enabled

**Local Development Environment:**
- macOS/Linux/Windows with WSL2
- Git client
- kubectl (v1.24+)
- Helm 3.x
- Docker Desktop or Docker Engine
- Python 3.8+ with pip

**Required GCP Permissions:**
```bash
# Required IAM roles for your GCP account
roles/container.admin          # GKE cluster management
roles/compute.admin           # Compute resources
roles/storage.admin           # Cloud Storage access
roles/iam.serviceAccountUser  # Service account management
```

### System Requirements

**GKE Cluster Specifications:**
- **Node Pool**: 3-5 nodes (recommended: n1-standard-8 or e2-standard-8)
- **Machine Type**: At least 8 vCPUs, 32GB RAM per node
- **Disk Size**: 100GB SSD per node
- **Kubernetes Version**: 1.24+ (GKE default)

**Local Machine:**
- **RAM**: 16GB minimum, 32GB recommended
- **CPU**: 4+ cores
- **Storage**: 50GB free space
- **Network**: Stable internet connection

## Step 1: Environment Setup

### 1.1 Install Required Tools

**macOS (using Homebrew):**
```bash
# Install Google Cloud SDK
brew install --cask google-cloud-sdk

# Install kubectl
brew install kubectl

# Install Helm
brew install helm

# Install Python dependencies
brew install python@3.8
```

**Ubuntu/Debian:**
```bash
# Install Google Cloud SDK
echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" | sudo tee -a /etc/apt/sources.list.d/google-cloud-sdk.list
curl https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo apt-key --keyring /usr/share/keyrings/cloud.google.gpg add -
sudo apt-get update && sudo apt-get install google-cloud-sdk

# Install kubectl
sudo apt-get install kubectl

# Install Helm
curl https://baltocdn.com/helm/signing.asc | gpg --dearmor | sudo tee /usr/share/keyrings/helm.gpg > /dev/null
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/helm.gpg] https://baltocdn.com/helm/stable/debian/ all main" | sudo tee /etc/apt/sources.list.d/helm-stable-debian.list
sudo apt-get update && sudo apt-get install helm

# Install Python
sudo apt-get install python3 python3-pip
```

### 1.2 Configure Google Cloud SDK

```bash
# Initialize gcloud (follow interactive prompts)
gcloud init

# Set your GCP project
export GCP_PROJECT="your-project-id"
gcloud config set project $GCP_PROJECT

# Authenticate
gcloud auth login
gcloud auth application-default login

# Verify configuration
gcloud config list
gcloud projects list
```

### 1.3 Enable Required GCP APIs

```bash
# Enable necessary APIs for the project
gcloud services enable container.googleapis.com    # GKE
gcloud services enable storage-api.googleapis.com  # Cloud Storage
gcloud services enable compute.googleapis.com      # Compute Engine
gcloud services enable iam.googleapis.com          # IAM
gcloud services enable monitoring.googleapis.com   # Cloud Monitoring
gcloud services enable logging.googleapis.com      # Cloud Logging
gcloud services enable sqladmin.googleapis.com     # Cloud SQL (optional)

# Verify APIs are enabled
gcloud services list --enabled | grep -E "(container|storage|compute|iam|monitoring|logging)"
```

### 1.4 Clone and Setup Repository

```bash
# Clone the repository
git clone https://github.com/your-org/fraud-detection-mlops.git
cd fraud-detection-mlops

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Verify installations
python --version
pip --version
kubectl version --client
helm version
gcloud version
```

## Step 2: Create GKE Cluster

### 2.1 Create GKE Cluster

```bash
# Set cluster configuration variables
export CLUSTER_NAME="fraud-detection-cluster"
export REGION="us-central1"
export ZONE="us-central1-a"
export NODE_COUNT="3"
export MACHINE_TYPE="e2-standard-8"  # 8 vCPUs, 32GB RAM

# Create GKE cluster with autopilot (recommended for simplicity)
gcloud container clusters create-auto $CLUSTER_NAME \
  --region=$REGION \
  --project=$GCP_PROJECT

# Alternative: Create standard cluster with custom node pool
# gcloud container clusters create $CLUSTER_NAME \
#   --region=$REGION \
#   --node-locations=$ZONE \
#   --num-nodes=$NODE_COUNT \
#   --machine-type=$MACHINE_TYPE \
#   --disk-size=100GB \
#   --disk-type=pd-ssd \
#   --enable-ip-alias \
#   --enable-autoscaling \
#   --min-nodes=1 \
#   --max-nodes=5 \
#   --enable-network-policy \
#   --enable-stackdriver-kubernetes
```

### 2.2 Configure kubectl

```bash
# Get cluster credentials
gcloud container clusters get-credentials $CLUSTER_NAME \
  --region=$REGION \
  --project=$GCP_PROJECT

# Verify cluster connection
kubectl cluster-info
kubectl get nodes
kubectl get namespaces
```

### 2.3 Create GCP Service Account

```bash
# Create service account for the platform
export SA_NAME="fraud-detection-sa"
export SA_EMAIL="$SA_NAME@$GCP_PROJECT.iam.gserviceaccount.com"

gcloud iam service-accounts create $SA_NAME \
  --description="Service account for fraud detection MLOps platform" \
  --display-name="Fraud Detection SA"

# Grant necessary permissions
gcloud projects add-iam-policy-binding $GCP_PROJECT \
  --member="serviceAccount:$SA_EMAIL" \
  --role="roles/storage.admin"

gcloud projects add-iam-policy-binding $GCP_PROJECT \
  --member="serviceAccount:$SA_EMAIL" \
  --role="roles/monitoring.viewer"

gcloud projects add-iam-policy-binding $GCP_PROJECT \
  --member="serviceAccount:$SA_EMAIL" \
  --role="roles/logging.logWriter"

# Create and download service account key
gcloud iam service-accounts keys create service-account-key.json \
  --iam-account=$SA_EMAIL

# Store the key securely (we'll use it later)
mkdir -p secrets
mv service-account-key.json secrets/
```

### 2.4 Create Cloud Storage Buckets

```bash
# Create buckets for data and artifacts
export DATA_BUCKET="fraud-detection-data-$GCP_PROJECT"
export ARTIFACT_BUCKET="fraud-detection-artifacts-$GCP_PROJECT"
export REGISTRY_BUCKET="fraud-detection-registry-$GCP_PROJECT"
export OFFLINE_BUCKET="fraud-detection-offline-$GCP_PROJECT"

# Create buckets
gsutil mb -p $GCP_PROJECT -l $REGION gs://$DATA_BUCKET/
gsutil mb -p $GCP_PROJECT -l $REGION gs://$ARTIFACT_BUCKET/
gsutil mb -p $GCP_PROJECT -l $REGION gs://$REGISTRY_BUCKET/
gsutil mb -p $GCP_PROJECT -l $REGION gs://$OFFLINE_BUCKET/

# Set bucket permissions (allow service account access)
gsutil iam ch serviceAccount:$SA_EMAIL:objectAdmin gs://$DATA_BUCKET/
gsutil iam ch serviceAccount:$SA_EMAIL:objectAdmin gs://$ARTIFACT_BUCKET/
gsutil iam ch serviceAccount:$SA_EMAIL:objectAdmin gs://$REGISTRY_BUCKET/
gsutil iam ch serviceAccount:$SA_EMAIL:objectAdmin gs://$OFFLINE_BUCKET/

# Verify buckets
gsutil ls -p $GCP_PROJECT
```

## Step 3: Deploy Core Infrastructure

### 3.1 Create Namespace

```bash
# Create dedicated namespace for the platform
kubectl create namespace fraud-infra

# Label namespace for network policies
kubectl label namespace fraud-infra name=fraud-infra

# Verify namespace
kubectl get namespaces
```

### 3.2 Deploy Secrets

```bash
# Create secrets for service accounts and credentials
kubectl create secret generic gcp-service-account \
  --from-file=service-account-key.json=secrets/service-account-key.json \
  --namespace=fraud-infra

# Create database and storage secrets
kubectl apply -f infra/secrets/secrets.yaml

# Verify secrets
kubectl get secrets -n fraud-infra
```

### 3.3 Deploy Network Policies

```bash
# Apply network policies for security
kubectl apply -f infra/network-policies/fraud-infra-netpol.yaml

# Verify network policies
kubectl get networkpolicies -n fraud-infra
```

### 3.4 Deploy PostgreSQL

```bash
# Add Bitnami Helm repository
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update

# Install PostgreSQL
helm install postgresql infra/helm/postgresql \
  --namespace fraud-infra \
  --values infra/helm/postgresql/values.yaml \
  --wait

# Verify PostgreSQL deployment
kubectl get pods -n fraud-infra | grep postgresql
kubectl get svc -n fraud-infra | grep postgresql

# Test database connection
export POSTGRES_PASSWORD=$(kubectl get secret --namespace fraud-infra postgresql -o jsonpath="{.data.postgresql-password}" | base64 -d)
kubectl run postgresql-client --rm --tty -i --restart='Never' --namespace fraud-infra \
  --image docker.io/bitnami/postgresql:15.1.0-debian-11-r0 \
  --env="PGPASSWORD=$POSTGRES_PASSWORD" \
  --command -- psql --host postgresql -U postgres -d postgres -p 5432 -c "SELECT version();"
```

### 3.5 Deploy MinIO (Object Storage)

```bash
# Install MinIO using Helm
helm install minio infra/helm/minio \
  --namespace fraud-infra \
  --values infra/helm/minio/values.yaml \
  --wait

# Verify MinIO deployment
kubectl get pods -n fraud-infra | grep minio
kubectl get svc -n fraud-infra | grep minio

# Get MinIO access credentials
export MINIO_ACCESS_KEY=$(kubectl get secret --namespace fraud-infra minio -o jsonpath="{.data.access-key}" | base64 -d)
export MINIO_SECRET_KEY=$(kubectl get secret --namespace fraud-infra minio -o jsonpath="{.data.secret-key}" | base64 -d)

# Test MinIO connection (port forward for testing)
kubectl port-forward svc/minio -n fraud-infra 9000:9000 &
curl -f http://localhost:9000/minio/health/live
```

### 3.6 Deploy Redis (Feature Store Online Store)

```bash
# Install Redis using Helm
helm install redis bitnami/redis \
  --namespace fraud-infra \
  --set auth.password="secure-redis-password" \
  --set persistence.enabled=true \
  --set persistence.size=10Gi \
  --wait

# Store Redis password as secret
kubectl create secret generic redis-secret \
  --from-literal=password="secure-redis-password" \
  --namespace=fraud-infra

# Verify Redis deployment
kubectl get pods -n fraud-infra | grep redis
kubectl get svc -n fraud-infra | grep redis
```

## Step 4: Deploy ML Platform Components

### 4.1 Deploy MLflow

```bash
# Install MLflow
helm install mlflow infra/helm/mlflow \
  --namespace fraud-infra \
  --values infra/helm/mlflow/values.yaml \
  --set backendStore.postgres.connectionString="postgresql://postgres:$POSTGRES_PASSWORD@postgresql.fraud-infra.svc.cluster.local:5432/mlflow" \
  --set defaultArtifactRoot="s3://$ARTIFACT_BUCKET/" \
  --wait

# Verify MLflow deployment
kubectl get pods -n fraud-infra | grep mlflow
kubectl get svc -n fraud-infra | grep mlflow

# Get MLflow URL
export MLFLOW_URL=$(kubectl get svc mlflow -n fraud-infra -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "MLflow UI: http://$MLFLOW_URL:5000"
```

### 4.2 Deploy Feast Feature Store

```bash
# Install Feast
helm install feast infra/helm/feast \
  --namespace fraud-infra \
  --values infra/helm/feast/values.yaml \
  --set postgresql.connectionString="postgresql://postgres:$POSTGRES_PASSWORD@postgresql.fraud-infra.svc.cluster.local:5432/feast" \
  --set redis.connectionString="redis://redis.fraud-infra.svc.cluster.local:6379" \
  --wait

# Verify Feast deployment
kubectl get pods -n fraud-infra | grep feast
kubectl get svc -n fraud-infra | grep feast
```

### 4.3 Deploy Kubeflow Pipelines

```bash
# Add Kubeflow Helm repository
helm repo add kubeflow https://charts.kubeflow.org
helm repo update

# Install Kubeflow Pipelines
helm install kubeflow-pipelines kubeflow/kubeflow-pipelines \
  --namespace fraud-infra \
  --values infra/helm/kubeflow/values.yaml \
  --wait

# Verify Kubeflow deployment
kubectl get pods -n fraud-infra | grep kubeflow
kubectl get svc -n fraud-infra | grep kubeflow

# Get Kubeflow Pipelines UI URL
export KF_PIPELINES_URL=$(kubectl get svc ml-pipeline-ui -n fraud-infra -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "Kubeflow Pipelines UI: http://$KF_PIPELINES_URL:8888"
```

## Step 5: Deploy Monitoring Stack

### 5.1 Deploy Prometheus

```bash
# Add Prometheus Helm repository
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Install Prometheus
helm install prometheus infra/helm/prometheus \
  --namespace fraud-infra \
  --values infra/helm/prometheus/values.yaml \
  --wait

# Verify Prometheus deployment
kubectl get pods -n fraud-infra | grep prometheus
kubectl get svc -n fraud-infra | grep prometheus
```

### 5.2 Deploy Grafana

```bash
# Install Grafana
helm install grafana infra/helm/grafana \
  --namespace fraud-infra \
  --values infra/helm/grafana/values.yaml \
  --set adminPassword="secure-admin-password" \
  --wait

# Verify Grafana deployment
kubectl get pods -n fraud-infra | grep grafana
kubectl get svc -n fraud-infra | grep grafana

# Get Grafana URL
export GRAFANA_URL=$(kubectl get svc grafana -n fraud-infra -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "Grafana UI: http://$GRAFANA_URL:3000"
echo "Grafana Admin: admin / secure-admin-password"
```

### 5.3 Deploy Loki (Log Aggregation)

```bash
# Add Loki Helm repository
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

# Install Loki
helm install loki infra/helm/loki \
  --namespace fraud-infra \
  --values infra/helm/loki/values.yaml \
  --wait

# Verify Loki deployment
kubectl get pods -n fraud-infra | grep loki
kubectl get svc -n fraud-infra | grep loki
```

## Step 6: Deploy ML Pipelines

### 6.1 Build and Push Docker Images

```bash
# Set Docker registry (use GCR or Artifact Registry)
export DOCKER_REGISTRY="gcr.io/$GCP_PROJECT"
export IMAGE_TAG="v1.0.0"

# Build pipeline component images
docker build -f pipelines/components/Dockerfile.ingest -t $DOCKER_REGISTRY/fraud-ingest:$IMAGE_TAG .
docker build -f pipelines/components/Dockerfile.validate -t $DOCKER_REGISTRY/fraud-validate:$IMAGE_TAG .
docker build -f pipelines/components/Dockerfile.train -t $DOCKER_REGISTRY/fraud-train:$IMAGE_TAG .
docker build -f pipelines/components/Dockerfile.register -t $DOCKER_REGISTRY/fraud-register:$IMAGE_TAG .
docker build -f pipelines/components/Dockerfile.deploy -t $DOCKER_REGISTRY/fraud-deploy:$IMAGE_TAG .
docker build -f pipelines/components/Dockerfile.drift -t $DOCKER_REGISTRY/fraud-drift:$IMAGE_TAG .

# Authenticate Docker with GCR
gcloud auth configure-docker

# Push images
docker push $DOCKER_REGISTRY/fraud-ingest:$IMAGE_TAG
docker push $DOCKER_REGISTRY/fraud-validate:$IMAGE_TAG
docker push $DOCKER_REGISTRY/fraud-train:$IMAGE_TAG
docker push $DOCKER_REGISTRY/fraud-register:$IMAGE_TAG
docker push $DOCKER_REGISTRY/fraud-deploy:$IMAGE_TAG
docker push $DOCKER_REGISTRY/fraud-drift:$IMAGE_TAG

# Verify images
gcloud container images list --repository=$DOCKER_REGISTRY
```

### 6.2 Update Pipeline Definitions

```bash
# Update pipeline YAML with correct image references
sed -i "s|gcr.io/project-id|$DOCKER_REGISTRY|g" pipelines/pipelines/fraud_detection_pipeline.py
sed -i "s|v1.0.0|$IMAGE_TAG|g" pipelines/pipelines/fraud_detection_pipeline.py

# Compile pipeline to YAML
python pipelines/pipelines/fraud_detection_pipeline.py

# Verify pipeline YAML
ls -la pipelines/pipelines/*.yaml
```

### 6.3 Deploy Pipelines to Kubeflow

```bash
# Upload pipeline to Kubeflow
python -c "
from kfp import Client
client = Client(host='http://$KF_PIPELINES_URL:8888')
pipeline = client.upload_pipeline(
    pipeline_package_path='pipelines/pipelines/fraud_detection_pipeline.yaml',
    pipeline_name='fraud-detection-pipeline'
)
print(f'Pipeline uploaded: {pipeline.id}')
"

# Create experiment
python -c "
from kfp import Client
client = Client(host='http://$KF_PIPELINES_URL:8888')
experiment = client.create_experiment('fraud-detection-experiment')
print(f'Experiment created: {experiment.id}')
"
```

## Step 7: Deploy Model Serving

### 7.1 Deploy KServe

```bash
# Install KServe
helm install kserve infra/helm/kserve \
  --namespace fraud-infra \
  --values infra/helm/kserve/values.yaml \
  --wait

# Verify KServe deployment
kubectl get pods -n fraud-infra | grep kserve
kubectl get svc -n fraud-infra | grep kserve
```

### 7.2 Create InferenceService

```bash
# Deploy model serving (initially with a placeholder model)
kubectl apply -f - <<EOF
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata:
  name: fraud-detection-model
  namespace: fraud-infra
spec:
  predictor:
    sklearn:
      storageUri: "gs://$ARTIFACT_BUCKET/models/placeholder.pkl"
      resources:
        requests:
          memory: "1Gi"
          cpu: "500m"
        limits:
          memory: "2Gi"
          cpu: "1000m"
EOF

# Verify InferenceService
kubectl get inferenceservices -n fraud-infra
kubectl get pods -n fraud-infra | grep fraud-detection-model
```

## Step 8: Configure and Test

### 8.1 Configure Feast Feature Store

```bash
# Update feature store configuration for GKE
cat > features/feast/feature_store_gke.yaml << EOF
project: fraud_detection
registry: gs://$REGISTRY_BUCKET/fraud_detection.db
provider: gcp
online_store:
  type: redis
  connection_string: redis://redis.fraud-infra.svc.cluster.local:6379
offline_store:
  type: bigquery
  dataset: fraud_detection_features
  project_id: $GCP_PROJECT
entity_key_serialization_version: 2
EOF

# Apply feature definitions
feast apply --feature-store-config features/feast/feature_store_gke.yaml

# Materialize initial features
feast materialize-incremental $(date -u +%Y-%m-%dT%H:%M:%S) \
  --feature-store-config features/feast/feature_store_gke.yaml
```

### 8.2 Run Initial Pipeline

```bash
# Trigger the fraud detection pipeline
python -c "
from kfp import Client
client = Client(host='http://$KF_PIPELINES_URL:8888')

# Get experiment
experiments = client.list_experiments()
experiment = next(e for e in experiments.experiments if e.name == 'fraud-detection-experiment')

# Get pipeline
pipelines = client.list_pipelines()
pipeline = next(p for p in pipelines.pipelines if p.name == 'fraud-detection-pipeline')

# Run pipeline
run = client.run_pipeline(
    experiment_id=experiment.id,
    job_name='initial-fraud-pipeline-run',
    pipeline_id=pipeline.id,
    params={
        'data_path': f'gs://$DATA_BUCKET/transactions/',
        'min_auc': 0.8
    }
)
print(f'Pipeline run started: {run.id}')
"
```

### 8.3 Configure Monitoring Dashboards

```bash
# Import Grafana dashboards
kubectl exec -n fraud-infra deployment/grafana -- \
  grafana-cli admin reset-admin-password secure-admin-password

# Access Grafana and import dashboards from monitoring/grafana/
echo "Grafana URL: http://$GRAFANA_URL:3000"
echo "Username: admin"
echo "Password: secure-admin-password"
```

### 8.4 Set Up Ingress (Optional)

```bash
# Create ingress for external access
kubectl apply -f - <<EOF
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: fraud-detection-ingress
  namespace: fraud-infra
  annotations:
    kubernetes.io/ingress.class: "gce"
spec:
  rules:
  - host: mlflow.your-domain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: mlflow
            port:
              number: 5000
  - host: kubeflow.your-domain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: ml-pipeline-ui
            port:
              number: 80
EOF
```

## Step 9: Validation and Testing

### 9.1 Test Core Services

```bash
# Test PostgreSQL
kubectl exec -n fraud-infra deployment/postgresql -- \
  psql -U postgres -c "SELECT version();"

# Test MinIO
kubectl port-forward svc/minio -n fraud-infra 9000:9000 &
curl http://localhost:9000/minio/health/live

# Test Redis
kubectl exec -n fraud-infra deployment/redis-master -- \
  redis-cli ping

# Test MLflow
curl http://$MLFLOW_URL:5000/health

# Test Kubeflow Pipelines
curl http://$KF_PIPELINES_URL:8888/pipelines
```

### 9.2 Test ML Pipeline Execution

```bash
# Monitor pipeline execution
kubectl get pods -n fraud-infra | grep fraud

# Check pipeline logs
kubectl logs -n fraud-infra -l pipelines.kubeflow.org/pipeline= \
  --tail=100

# Verify MLflow experiments
curl "http://$MLFLOW_URL:5000/api/2.0/mlflow/experiments/list"

# Check model registry
curl "http://$MLFLOW_URL:5000/api/2.0/mlflow/registered-models/list"
```

### 9.3 Test Model Serving

```bash
# Test inference service
kubectl get inferenceservices -n fraud-infra

# Get service endpoint
export INFERENCE_URL=$(kubectl get inferenceservice fraud-detection-model -n fraud-infra -o jsonpath='{.status.url}')
echo "Inference URL: $INFERENCE_URL"

# Test prediction (if model is deployed)
curl -X POST "$INFERENCE_URL/v1/models/fraud-detection-model:predict" \
  -H "Content-Type: application/json" \
  -d '{
    "instances": [{
      "amount": 1000.0,
      "merchant_risk": 0.3,
      "user_velocity": 5,
      "geo_distance": 150.0
    }]
  }'
```

### 9.4 Test Monitoring

```bash
# Test Prometheus metrics
kubectl port-forward svc/prometheus-server -n fraud-infra 9090:9090 &
curl http://localhost:9090/api/v1/query?query=up

# Test Grafana
curl http://$GRAFANA_URL:3000/api/health

# Check Loki logs
kubectl port-forward svc/loki -n fraud-infra 3100:3100 &
curl "http://localhost:3100/loki/api/v1/query?query={app=\"mlflow\"}"
```

## Step 10: Production Optimization

### 10.1 Configure Autoscaling

```bash
# Enable HPA for MLflow
kubectl autoscale deployment mlflow \
  --cpu-percent=70 \
  --min=1 \
  --max=5 \
  -n fraud-infra

# Enable HPA for model serving
kubectl autoscale inferenceservice fraud-detection-model \
  --cpu-percent=70 \
  --min=1 \
  --max=10 \
  -n fraud-infra
```

### 10.2 Set Up Backups

```bash
# Configure PostgreSQL backups
kubectl apply -f - <<EOF
apiVersion: batch/v1
kind: CronJob
metadata:
  name: postgresql-backup
  namespace: fraud-infra
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: backup
            image: bitnami/postgresql:15
            command:
            - /bin/bash
            - -c
            - pg_dumpall -h postgresql -U postgres > /backup/backup.sql
            env:
            - name: PGPASSWORD
              valueFrom:
                secretKeyRef:
                  name: postgresql
                  key: postgresql-password
            volumeMounts:
            - name: backup-volume
              mountPath: /backup
          volumes:
          - name: backup-volume
            persistentVolumeClaim:
              claimName: backup-pvc
          restartPolicy: OnFailure
EOF
```

### 10.3 Configure Security

```bash
# Enable Workload Identity
gcloud container clusters update $CLUSTER_NAME \
  --region=$REGION \
  --workload-pool=$GCP_PROJECT.svc.id.goog

# Create IAM policy bindings for workloads
gcloud iam service-accounts add-iam-policy-binding $SA_EMAIL \
  --role roles/iam.workloadIdentityUser \
  --member "serviceAccount:$GCP_PROJECT.svc.id.goog[fraud-infra/default]"
```

### 10.4 Set Up Cost Monitoring

```bash
# Enable cost allocation
gcloud beta billing budgets create fraud-detection-budget \
  --billing-account=$(gcloud beta billing accounts list --format="value(name)") \
  --display-name="Fraud Detection Budget" \
  --budget-amount=1000 \
  --threshold-rule=percent=50 \
  --threshold-rule=percent=90 \
  --threshold-rule=percent=100
```

## Step 11: Access and Usage

### 11.1 Service Endpoints

```bash
echo "=== Service Endpoints ==="
echo "Kubeflow Pipelines UI: http://$KF_PIPELINES_URL:8888"
echo "MLflow UI: http://$MLFLOW_URL:5000"
echo "Grafana: http://$GRAFANA_URL:3000 (admin/secure-admin-password)"
echo "MinIO Console: http://$(kubectl get svc minio -n fraud-infra -o jsonpath='{.status.loadBalancer.ingress[0].ip}'):9001"
echo "Feast UI: http://$(kubectl get svc feast-feature-server -n fraud-infra -o jsonpath='{.status.loadBalancer.ingress[0].ip}'):6565"
```

### 11.2 API Usage Examples

```bash
# Test fraud detection API
curl -X POST "$INFERENCE_URL/v1/models/fraud-detection-model:predict" \
  -H "Content-Type: application/json" \
  -d '{
    "instances": [{
      "amount": 500.0,
      "merchant_risk": 0.1,
      "user_velocity": 2,
      "geo_distance": 50.0
    }]
  }'

# Check pipeline status
curl "http://$KF_PIPELINES_URL:8888/pipeline/apis/v1beta1/runs"

# Query MLflow experiments
curl "http://$MLFLOW_URL:5000/api/2.0/mlflow/experiments/list"
```

### 11.3 Monitoring Dashboards

```bash
# Access Grafana dashboards
echo "Grafana URL: http://$GRAFANA_URL:3000"
echo "Default dashboards:"
echo "- Kubernetes Cluster Monitoring"
echo "- PostgreSQL Database"
echo "- MinIO Object Storage"
echo "- Fraud Detection ML Metrics"
echo "- KServe Model Serving"
```

## Step 12: Maintenance and Troubleshooting

### 12.1 Common Issues and Solutions

**Pipeline Fails to Start:**
```bash
# Check Kubeflow logs
kubectl logs -n fraud-infra deployment/ml-pipeline

# Verify service accounts
kubectl get serviceaccounts -n fraud-infra

# Check resource quotas
kubectl describe quota -n fraud-infra
```

**Model Serving Issues:**
```bash
# Check InferenceService status
kubectl describe inferenceservice fraud-detection-model -n fraud-infra

# View KServe controller logs
kubectl logs -n fraud-infra deployment/kserve-controller
```

**Database Connection Issues:**
```bash
# Test PostgreSQL connectivity
kubectl exec -n fraud-infra deployment/postgresql -- \
  psql -U postgres -c "SELECT 1;"

# Check connection from pods
kubectl exec -n fraud-infra deployment/mlflow -- \
  nc -zv postgresql.fraud-infra.svc.cluster.local 5432
```

### 12.2 Backup and Recovery

```bash
# Manual PostgreSQL backup
kubectl exec -n fraud-infra deployment/postgresql -- \
  pg_dumpall -U postgres > backup.sql

# Backup to GCS
gsutil cp backup.sql gs://$DATA_BUCKET/backups/$(date +%Y%m%d_%H%M%S)_backup.sql

# Restore from backup
kubectl exec -n fraud-infra deployment/postgresql -- \
  psql -U postgres < backup.sql
```

### 12.3 Performance Monitoring

```bash
# Monitor cluster resources
kubectl top nodes
kubectl top pods -n fraud-infra

# Check autoscaling
kubectl get hpa -n fraud-infra

# Monitor costs
gcloud billing accounts list
gcloud beta billing budgets list
```

## Step 13: Documentation and Handover

### 13.1 Create Runbook

```bash
# Document all service endpoints and credentials
cat > runbook.md << EOF
# Fraud Detection Platform Runbook

## Service Endpoints
- Kubeflow Pipelines: http://$KF_PIPELINES_URL:8888
- MLflow: http://$MLFLOW_URL:5000
- Grafana: http://$GRAFANA_URL:3000

## Credentials
- Grafana Admin: admin / secure-admin-password
- MinIO: $MINIO_ACCESS_KEY / $MINIO_SECRET_KEY
- PostgreSQL: postgres / $POSTGRES_PASSWORD

## Key Commands
- View pods: kubectl get pods -n fraud-infra
- Check logs: kubectl logs -n fraud-infra deployment/<service>
- Scale service: kubectl scale deployment <service> --replicas=3 -n fraud-infra

## Emergency Contacts
- DevOps Team: devops@company.com
- ML Team: ml@company.com
EOF
```

### 13.2 Set Up Alerts

```bash
# Configure alert policies in GCP Monitoring
gcloud alpha monitoring policies create \
  --display-name="Fraud Detection Platform Health" \
  --conditions="resource.type = k8s_container AND resource.labels.cluster_name = $CLUSTER_NAME AND metric.type = kubernetes.io/container/cpu/core_usage_time AND metric.labels.container_name = mlflow AND group_by_fields = resource.label.pod_name AND aligner = ALIGN_RATE AND aligner_period = 60s AND aggregator = AGGREGATE_SUM AND comparison = COMPARISON_GT AND threshold = 0.8 AND duration = 300s AND trigger_count = 1" \
  --notification-channels="email@example.com"
```

## Success Validation

Your fraud detection MLOps platform is successfully deployed when:

**All services are running:**
```bash
kubectl get pods -n fraud-infra
# All pods should be Running or Completed
```

**UIs are accessible:**
- Kubeflow Pipelines UI loads
- MLflow UI shows experiments
- Grafana dashboards display metrics

**Pipeline executes successfully:**
```bash
# Check for completed pipeline runs
kubectl get pods -n fraud-infra | grep fraud
```

**Model serving works:**
```bash
# Test inference API
curl -X POST "$INFERENCE_URL/v1/models/fraud-detection-model:predict" \
  -H "Content-Type: application/json" \
  -d '{"instances": [{"amount": 100.0, "merchant_risk": 0.2, "user_velocity": 1, "geo_distance": 10.0}]}'
```

**Monitoring is functional:**
- Prometheus scrapes metrics
- Grafana shows dashboards
- Alerts are configured

## Next Steps

1. **Load Test**: Run performance tests with realistic data volumes
2. **Security Audit**: Conduct security assessment and penetration testing
3. **Compliance**: Ensure GDPR/HIPAA compliance for financial data
4. **CI/CD**: Set up automated deployment pipelines
5. **Documentation**: Complete user guides and API documentation

---

**Congratulations!** You now have a fully functional, production-ready fraud detection MLOps platform running on GKE. The platform includes end-to-end ML pipeline orchestration, model serving, monitoring, and governance capabilities.