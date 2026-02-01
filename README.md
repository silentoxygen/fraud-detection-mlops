# ** WIP: STILL FIXING SOME BUGS **
# Fraud Detection MLOps Platform: A Complete Production-Ready Implementation

> **"From Data to Deployment: Building Enterprise-Grade ML Systems"**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Kubernetes](https://img.shields.io/badge/kubernetes-1.24+-326ce5.svg)](https://kubernetes.io/)
[![MLOps](https://img.shields.io/badge/MLOps-Production--Ready-green.svg)]()

## Table of Contents

- [What You'll Learn](#-what-youll-learn)
- [Architecture Overview](#️-architecture-overview)
- [Understanding Fraud Detection](#-understanding-fraud-detection)
- [Quick Start Guide](#-quick-start-guide)
- [GKE Deployment Guide](#️-gke-deployment-guide)
- [Deep Dive: Technology Stack](#-deep-dive-technology-stack)
- [Pipeline Components Explained](#-pipeline-components-explained)
- [Monitoring & Drift Detection](#-monitoring--drift-detection)
- [Production Readiness Features](#️-production-readiness-features)
- [Hands-On Tutorials](#-hands-on-tutorials)
- [Troubleshooting Guide](#-troubleshooting-guide)
- [Advanced Topics](#-advanced-topics)
- [Contributing](#-contributing)

---

## What You'll Learn

This repository is a comprehensive **MLOps Project**. By the end, you'll understand:

### **System Architecture**
- How to design scalable ML platforms
- Microservices architecture for ML workloads
- Infrastructure as Code principles

### **Machine Learning Operations**
- End-to-end ML pipeline orchestration
- Model versioning and registry patterns
- Automated model deployment strategies

### **Data Engineering**
- Feature store implementation
- Data validation and quality checks
- Real-time vs batch processing

### **Production Engineering**
- Containerization best practices
- Kubernetes resource management
- Security and compliance in ML systems

### **Business Value**
- Fraud detection algorithms and metrics
- Real-time inference optimization
- Continuous learning systems

---

## Architecture Overview

### The Big Picture

Imagine you're building a fraud detection system for a major bank. Every transaction needs to be evaluated in milliseconds, models need to adapt to new fraud patterns, and the entire system must be bulletproof.

```
┌─────────────────────────────────────────────────────────────────┐
│                    FRAUD DETECTION PLATFORM                     │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐          │
│  │  DATA FLOW  │───▶│   ML FLOW   │───▶│ MONITORING  │          │
│  │             │    │             │    │             │          │
│  │ • Ingest    │    │ • Train     │    │ • Metrics   │          │
│  │ • Validate  │    │ • Deploy    │    │ • Alerts    │          │
│  │ • Transform │    │ • Serve     │    │ • Drift     │          │
│  └─────────────┘    └─────────────┘    └─────────────┘          │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐ ┌────────────┐ ┌─────────────┐             │
│  │ INFRASTRUCTURE  │ │  MODELS    │ │ EXPERIMENTS │             │
│  │                 │ │            │ │             │             │
│  │ • Kubernetes    │ │ • Registry │ │• Tracking   │             │
│  │ • Storage       │ │ • Serving  │ │• Metrics    │             │
│  │ • Monitoring    │ │ • Scaling  │ │• Comparison │             │
│  └─────────────────┘ └────────────┘ └─────────────┘             │
└─────────────────────────────────────────────────────────────────┘
```

### Core Components

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Orchestration** | Kubeflow Pipelines | Workflow management |
| **Experiment Tracking** | MLflow | Model versioning & metrics |
| **Feature Store** | Feast | Feature management |
| **Model Serving** | KServe | Real-time inference |
| **Monitoring** | Prometheus + Grafana | System observability |
| **Drift Detection** | Evidently AI | Data quality monitoring |
| **Storage** | MinIO (S3) | Object storage |
| **Database** | PostgreSQL | Metadata storage |

---

## Understanding Fraud Detection

### What is Fraud Detection?

**Fraud detection** is a classic **classification problem** where we predict whether a transaction is fraudulent based on patterns in historical data.

### Key Challenges

1. **Class Imbalance**: Fraud represents <1% of transactions
2. **Concept Drift**: Fraud patterns change over time
3. **Real-time Requirements**: Decisions must be made in milliseconds
4. **Feature Engineering**: Creating meaningful fraud indicators

### Common Fraud Indicators

```python
# Example features used in fraud detection
fraud_features = {
    'transaction_velocity': 'transactions per hour by user',
    'amount_anomaly': 'deviation from user\'s normal spending',
    'merchant_risk': 'historical fraud rate by merchant',
    'geographic_anomaly': 'unusual location for user',
    'device_fingerprint': 'device characteristics',
    'time_patterns': 'unusual timing patterns',
    'peer_group_analysis': 'comparison with similar users'
}
```

### Evaluation Metrics

Unlike accuracy, fraud detection uses specialized metrics:

```python
from sklearn.metrics import classification_report, roc_auc_score

# Key metrics for fraud detection
def evaluate_fraud_model(y_true, y_pred_proba):
    auc = roc_auc_score(y_true, y_pred_proba)

    # Precision at different recall levels
    # (We care more about catching fraud than false positives)
    precision_at_recall = {
        'recall_80%': precision_at_k(y_true, y_pred_proba, k=0.8),
        'recall_90%': precision_at_k(y_true, y_pred_proba, k=0.9),
        'recall_95%': precision_at_k(y_true, y_pred_proba, k=0.95)
    }

    return {
        'auc': auc,
        'precision_at_recall': precision_at_recall
    }
```

---

## 🚀 Quick Start Guide

### Prerequisites

**Hardware Requirements:**
- 8+ CPU cores
- 32GB+ RAM
- 50GB+ disk space

**Software Requirements:**
- macOS/Linux
- Docker Desktop
- kubectl
- Helm 3.x

### 1. Environment Setup

```bash
# Clone the repository
git clone https://github.com/your-org/fraud-detection-mlops.git
cd fraud-detection-mlops

# Install Python dependencies
pip install -r requirements.txt

# Verify installations
kubectl version --client
helm version
docker --version
```

### 2. Local Kubernetes Setup

```bash
# Start Minikube with adequate resources
minikube start --cpus=8 --memory=32g --driver=hyperkit

# Enable required addons
minikube addons enable ingress
minikube addons enable metrics-server
```

### 3. Deploy Infrastructure

```bash
# Phase 1: Core infrastructure
./scripts/setup_phase1.sh
./scripts/deploy_phase1.sh

# Phase 2: Kubeflow
./scripts/setup_phase2.sh
./scripts/deploy_phase2.sh

# Phase 3: MLflow
./scripts/deploy_phase3.sh

# Phase 4: Feature store
./scripts/deploy_phase4.sh

# Phase 5: Data validation
./scripts/setup_phase5.sh

# Phase 6: Pipelines
./scripts/deploy_phase6.sh

# Phase 7: CI/CD
# (Already configured in .github/workflows/)

# Phase 8: Model serving
./scripts/deploy_phase8.sh

# Phase 9: Monitoring
./scripts/deploy_phase9.sh
```

### 4. Access Your Platform

```bash
# Kubeflow Pipelines UI
minikube service ml-pipeline-ui -n kubeflow

# MLflow UI
minikube service mlflow -n fraud-infra

# Grafana Dashboards
minikube service grafana -n fraud-infra

# MinIO Console
minikube service minio -n fraud-infra
```

---

## GKE Deployment Guide

For production deployment on Google Kubernetes Engine (GKE), follow our comprehensive step-by-step guide:

**[Complete GKE Deployment Guide](gke/README.md)**

This guide covers:
- **Prerequisites & Setup**: GCP account configuration, required tools, and permissions
- **GKE Cluster Creation**: Cluster provisioning with proper networking and security
- **Infrastructure Deployment**: PostgreSQL, MinIO, Redis, and core services
- **ML Platform Components**: MLflow, Feast feature store, and Kubeflow Pipelines
- **Monitoring Stack**: Prometheus, Grafana, and Loki for observability
- **ML Pipelines**: Docker image building and pipeline deployment
- **Model Serving**: KServe setup for production inference
- **Configuration & Testing**: Feature store setup and validation
- **Production Optimization**: Autoscaling, backups, security, and cost monitoring
- **Maintenance & Troubleshooting**: Common issues and performance monitoring

**Quick Access:**
```bash
# Navigate to deployment guide
cd gke
cat README.md
```

---

## 🔧 Deep Dive: Technology Stack

### Kubernetes: The Foundation

**Why Kubernetes?**
- **Scalability**: Handle varying ML workloads
- **Reliability**: Self-healing containers
- **Portability**: Run anywhere (cloud, on-prem, hybrid)

**Key Kubernetes Concepts Used:**

```yaml
# Example: Fraud detection deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fraud-inference
  namespace: fraud-infra
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fraud-inference
  template:
    metadata:
      labels:
        app: fraud-inference
    spec:
      containers:
      - name: fraud-model
        image: fraud-model:v1.0
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        ports:
        - containerPort: 8080
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 30
          periodSeconds: 10
```

### Kubeflow: ML Orchestration

**Kubeflow Pipelines** provide:

1. **Component Reusability**
2. **Pipeline Versioning**
3. **Experiment Tracking**
4. **Scheduled Runs**

```python
# Example pipeline component
from kfp.components import create_component_from_func

@create_component_from_func
def train_fraud_model(
    training_data: InputPath('CSV'),
    model_params: dict,
    model_output: OutputPath('joblib')
):
    """Train fraud detection model"""
    # Implementation here
    pass

# Create reusable component
train_op = create_component_from_func(
    func=train_fraud_model,
    base_image="python:3.8",
    packages_to_install=["scikit-learn", "pandas"]
)
```

### MLflow: Experiment Tracking

**MLflow Structure:**
```
mlruns/
├── 0/                          # Experiment ID
│   ├── meta.yaml              # Experiment metadata
│   └── runs/
│       ├── abc123/            # Run ID
│       │   ├── meta.yaml      # Run metadata
│       │   ├── params/        # Parameters
│       │   ├── metrics/       # Metrics
│       │   ├── artifacts/     # Models, plots
│       │   └── tags/          # Tags
```

**Usage Example:**
```python
import mlflow
import mlflow.sklearn

# Start experiment
mlflow.set_experiment("fraud-detection-v2")

with mlflow.start_run():
    # Log parameters
    mlflow.log_param("model_type", "random_forest")
    mlflow.log_param("n_estimators", 100)

    # Train model
    model = RandomForestClassifier(n_estimators=100)
    model.fit(X_train, y_train)

    # Log metrics
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    mlflow.log_metric("auc", auc)

    # Log model
    mlflow.sklearn.log_model(model, "fraud-model")
```

### Feast: Feature Store

**Why Feature Stores?**
- **Consistency**: Same features for training and inference
- **Reusability**: Features used across multiple models
- **Performance**: Optimized storage and retrieval

```python
# Feature definition
from feast import Entity, Feature, FeatureView, ValueType
from feast.infra.offline_stores.file import FileOfflineStore
from feast.infra.online_stores.redis import RedisOnlineStore

# Define entity
user = Entity(name="user_id", value_type=ValueType.STRING)

# Define features
user_features = FeatureView(
    name="user_transaction_features",
    entities=["user_id"],
    features=[
        Feature(name="transaction_count_24h", dtype=ValueType.INT64),
        Feature(name="avg_transaction_amount", dtype=ValueType.FLOAT),
        Feature(name="distinct_merchants_24h", dtype=ValueType.INT64),
    ],
    ttl=timedelta(days=1)
)
```

### KServe: Model Serving

**KServe Benefits:**
- **Auto-scaling**: Scale based on traffic
- **Canary deployments**: Gradual rollout
- **Multi-framework**: TensorFlow, PyTorch, sklearn
- **Istio integration**: Traffic management

```yaml
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata:
  name: fraud-detection-model
spec:
  predictor:
    model:
      modelFormat:
        name: sklearn
      storageUri: "s3://mlflow-models/fraud-model"
    minReplicas: 1
    maxReplicas: 10
    canaryTrafficPercent: 20  # A/B testing
```

---

## Pipeline Components Explained

### 1. Data Ingestion Component

**Purpose**: Ingest raw transaction data from various sources

```python
# pipelines/components/ingest_data.py
def ingest_data(
    data_path: str = "s3://fraud-data/transactions.csv",
    output_path: str = "/tmp/processed_data.csv"
) -> str:
    """
    Ingest and preprocess transaction data with lineage tracking.
    """

    # Setup MLflow for lineage
    mlflow.set_experiment("data-lineage")

    with mlflow.start_run(run_name="data-ingestion"):
        # Log input metadata
        mlflow.log_param("input_path", data_path)

        # Generate synthetic fraud data
        df = generate_fraud_dataset()

        # Basic preprocessing
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek

        # Log dataset statistics
        dataset_stats = {
            "num_rows": len(df),
            "fraud_ratio": df['is_fraud'].mean(),
            "avg_amount": df['amount'].mean()
        }
        mlflow.log_dict(dataset_stats, "dataset_stats.json")

        # Save processed data
        df.to_csv(output_path, index=False)

        return output_path
```

### 2. Data Validation Component

**Purpose**: Ensure data quality before training

```python
# pipelines/components/great_expectations_validation.py
def validate_fraud_data(
    data_path: str,
    expectations_suite: str = "fraud_expectations"
) -> str:
    """
    Validate transaction data using Great Expectations.
    """

    # Load data
    df = pd.read_csv(data_path)

    # Create expectations suite
    context = ge.get_context()
    suite = context.test_yaml_config(
        f"""
        expectations:
        - expectation_type: expect_column_to_exist
          kwargs:
            column: amount
        - expectation_type: expect_column_values_to_be_between
          kwargs:
            column: amount
            min_value: 0
            max_value: 10000
        - expectation_type: expect_column_values_to_not_be_null
          kwargs:
            column: user_id
    """)

    # Validate
    results = context.run_checkpoint(
        checkpoint_name="fraud_data_checkpoint",
        validations=[{"batch_request": df, "expectation_suite_name": suite}]
    )

    if not results.success:
        raise ValueError("Data validation failed")

    return data_path
```

### 3. Feature Engineering Component

**Purpose**: Create fraud detection features

```python
# pipelines/components/feast_integration.py
def get_features_from_feast(
    user_ids: str,
    timestamps: str,
    feature_store_path: str = "/tmp/feature_store"
) -> str:
    """
    Retrieve features from Feast feature store.
    """

    # Initialize Feast
    store = FeatureStore(repo_path=feature_store_path)

    # Define feature request
    features = [
        "user_transaction_features:transaction_count_24h",
        "user_transaction_features:avg_transaction_amount",
        "merchant_features:fraud_rate",
        "transaction_features:amount_zscore"
    ]

    # Get historical features
    training_df = store.get_historical_features(
        entity_df=user_transactions,
        features=features
    ).to_df()

    # Materialize features for online serving
    store.materialize_incremental(end_date=datetime.now())

    return training_df.to_csv(index=False)
```

### 4. Model Training Component

**Purpose**: Train fraud detection model with hyperparameter tuning

```python
# pipelines/components/train_model.py
def train_model(
    df_path: str,
    n_estimators: int = 100,
    max_depth: int = 10,
    test_size: float = 0.2
) -> str:
    """
    Train fraud detection model.
    """

    # Load data
    df = pd.read_csv(df_path)
    X = df.drop('is_fraud', axis=1)
    y = df['is_fraud']

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, stratify=y
    )

    # Train model
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        class_weight='balanced'  # Handle class imbalance
    )

    model.fit(X_train, y_train)

    # Evaluate
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_pred_proba)

    # Log to MLflow
    with mlflow.start_run():
        mlflow.log_param("n_estimators", n_estimators)
        mlflow.log_metric("test_auc", auc)
        mlflow.sklearn.log_model(model, "fraud-model")

    # Save model
    joblib.dump(model, "/tmp/fraud_model.pkl")

    return "/tmp/fraud_model.pkl"
```

### 5. Model Registration Component

**Purpose**: Register model in MLflow Model Registry

```python
# pipelines/components/register_model.py
def register_model(
    model_uri: str,
    name: str = "fraud-model",
    stage: str = "Staging"
) -> str:
    """
    Register model with audit logging.
    """

    # Register model
    model_version = mlflow.register_model(model_uri, name)

    # Transition to stage
    client = mlflow.tracking.MlflowClient()
    client.transition_model_version_stage(
        name=name,
        version=model_version.version,
        stage=stage
    )

    # Audit log
    audit_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "action": "model_registration",
        "model_name": name,
        "model_version": model_version.version,
        "stage": stage,
        "user": os.getenv("USER", "pipeline")
    }

    # Log audit
    with mlflow.start_run():
        mlflow.log_dict(audit_entry, "audit_log.json")

    return f"models:/{name}/{stage}"
```

### 6. Model Deployment Component

**Purpose**: Deploy model to KServe

```python
# pipelines/components/deploy_model/deploy_model.py
def deploy_model(
    model_uri: str,
    model_name: str = "fraud-model"
) -> str:
    """
    Deploy model to KServe.
    """

    from kubernetes import client, config
    from kserve import KServeClient
    from kserve import constants
    from kserve import utils
    from kserve import V1beta1InferenceService
    from kserve import V1beta1InferenceServiceSpec
    from kserve import V1beta1PredictorSpec
    from kserve import V1beta1ModelSpec
    from kserve import V1beta1ModelFormat

    # Create InferenceService spec
    isvc = V1beta1InferenceService(
        api_version=constants.KSERVE_V1BETA1,
        kind=constants.KSERVE_KIND,
        metadata=client.V1ObjectMeta(
            name=model_name,
            namespace="fraud-infra"
        ),
        spec=V1beta1InferenceServiceSpec(
            predictor=V1beta1PredictorSpec(
                model=V1beta1ModelSpec(
                    model_format=V1beta1ModelFormat(
                        name="sklearn"
                    ),
                    storage_uri=model_uri
                )
            )
        )
    )

    # Deploy
    kserve_client = KServeClient()
    kserve_client.create(isvc)

    return f"http://{model_name}.fraud-infra.svc.cluster.local/v1/models/{model_name}:predict"
```

---

## Monitoring & Drift Detection

### Prometheus Metrics

**Custom Metrics for ML:**
```python
# pipelines/components/drift_detection.py
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway

def detect_drift(...):
    # Calculate drift
    data_drift_score = calculate_data_drift(reference_data, current_data)

    # Push to Prometheus
    registry = CollectorRegistry()
    drift_gauge = Gauge('drift_data_score', 'Data drift score', registry=registry)
    drift_gauge.set(data_drift_score)

    push_to_gateway(prometheus_gateway, job='drift-detection', registry=registry)
```

### Evidently AI Integration

**Data Drift Detection:**
```python
from evidently import ColumnMapping
from evidently.report import Report
from evidently.metrics import DatasetDriftMetric

def detect_data_drift(reference_df, current_df):
    column_mapping = ColumnMapping()
    column_mapping.target = 'is_fraud'
    column_mapping.numerical_features = ['amount', 'transaction_count']

    report = Report(metrics=[DatasetDriftMetric()])
    report.run(reference_data=reference_df, current_data=current_df, column_mapping=column_mapping)

    result = report.as_dict()
    return result['metrics'][0]['result']['drift_score']
```

### Grafana Dashboards

**Key Panels:**
1. **Inference Latency**: `histogram_quantile(0.95, rate(kserve_request_duration_seconds_bucket[5m]))`
2. **Request Rate**: `rate(kserve_requests_total[5m])`
3. **Data Drift Score**: `drift_data_score`
4. **Model Accuracy**: Custom metric from prediction monitoring

---

## Production Readiness Features

### Reliability / SRE
- **Stateless Components**: All pipeline steps are stateless
- **Persistent Storage**: PostgreSQL, MinIO with PV/PVC
- **Retry Policies**: `set_retry(3)` in pipelines
- **HPA**: CPU/memory-based autoscaling
- **PDB**: Pod disruption budgets for availability

### Security
- **RBAC**: Namespace and cluster roles
- **Network Policies**: Pod-to-pod traffic control
- **Secrets**: Encrypted K8s secrets
- **Image Scanning**: Trivy in CI pipeline

### Observability
- **Prometheus**: Metrics collection
- **Grafana**: Visualization dashboards
- **Loki**: Centralized logging
- **Alerting**: Prometheus Alertmanager

### Governance
- **Model Registry**: MLflow with approval workflow
- **Audit Logs**: Complete audit trails
- **Data Lineage**: End-to-end data tracking

---

## Hands-On Tutorials

### Tutorial 1: Running Your First Pipeline

```bash
# 1. Access Kubeflow UI
minikube service ml-pipeline-ui -n kubeflow

# 2. Upload pipeline
python pipelines/pipelines/fraud_detection_pipeline.py

# 3. Create experiment
# - Go to Experiments → Create Experiment
# - Name: "fraud-detection-experiment"

# 4. Run pipeline
# - Click "Create Run"
# - Select pipeline: fraud-detection-pipeline
# - Set parameters:
#   - data_path: "s3://fraud-data/transactions.csv"
#   - min_auc: 0.8

# 5. Monitor execution
# - Watch logs in real-time
# - Check MLflow for metrics
```

### Tutorial 2: Model A/B Testing

```python
# Deploy canary model
from kserve import KServeClient

kserve_client = KServeClient()

# Update InferenceService with canary
kserve_client.patch(
    name="fraud-model",
    namespace="fraud-infra",
    body={
        "spec": {
            "predictor": {
                "canaryTrafficPercent": 20,
                "model": {
                    "storageUri": "s3://models/fraud-model-v2"
                }
            }
        }
    }
)
```

### Tutorial 3: Custom Metrics Monitoring

```python
# Add custom metrics to your model
from prometheus_client import Histogram, Counter

# Define metrics
inference_time = Histogram('fraud_inference_duration_seconds', 'Time for inference')
predictions_total = Counter('fraud_predictions_total', 'Total predictions', ['model_version'])

# Use in inference code
@inference_time.time()
def predict_fraud(transaction):
    # Your prediction logic
    prediction = model.predict_proba([transaction])[0]

    # Increment counter
    predictions_total.labels(model_version="v1.0").inc()

    return prediction
```

---

## Troubleshooting Guide

### Common Issues

**Pipeline Fails at Data Validation:**
```bash
# Check Great Expectations results
kubectl logs -n kubeflow <pipeline-pod>

# Validate data manually
python -c "
import pandas as pd
df = pd.read_csv('data.csv')
print('Null values:', df.isnull().sum())
print('Data types:', df.dtypes)
"
```

**Model Deployment Issues:**
```bash
# Check KServe logs
kubectl logs -n fraud-infra deployment/kserve-controller

# Verify model accessibility
kubectl exec -n fraud-infra minio-0 -- mc ls mlflow-models/
```

**Drift Detection Not Working:**
```bash
# Check Prometheus metrics
kubectl port-forward svc/prometheus 9090:9090 -n fraud-infra
# Visit http://localhost:9090 and query 'drift_data_score'
```

### Performance Tuning

**Optimize Inference Latency:**
```yaml
# KServe optimization
predictor:
  minReplicas: 3
  maxReplicas: 10
  resources:
    requests:
      cpu: 500m
      memory: 1Gi
    limits:
      cpu: 2000m
      memory: 4Gi
```

**Database Optimization:**
```sql
-- PostgreSQL indexes for MLflow
CREATE INDEX idx_run_experiment ON runs(experiment_id);
CREATE INDEX idx_metric_run ON metrics(run_uuid);
CREATE INDEX idx_param_run ON params(run_uuid);
```

---

## Advanced Topics

### Multi-Model Serving

**Pattern**: Serve multiple models for different fraud types

```yaml
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata:
  name: multi-fraud-model
spec:
  predictor:
    sklearn:
      storageUri: "s3://models/ensemble-model"
    transformers:
    - name: preprocessor
      image: fraud-preprocessor:latest
      command: ["python", "preprocess.py"]
    - name: postprocessor
      image: fraud-postprocessor:latest
      command: ["python", "postprocess.py"]
```

### Continuous Learning

**Retraining Strategy:**
```python
def should_retrain(drift_score, performance_drop, time_since_last_train):
    """
    Determine if model needs retraining
    """
    conditions = [
        drift_score > 0.1,  # Significant data drift
        performance_drop > 0.05,  # 5% accuracy drop
        time_since_last_train > timedelta(days=7)  # Weekly retrain
    ]

    return any(conditions)
```

### Cost Optimization

**Spot Instances for Training:**
```yaml
# Kubernetes node affinity for spot instances
affinity:
  nodeAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
    - weight: 100
      preference:
        matchExpressions:
        - key: instance-type
          operator: In
          values:
          - spot
```

### Chaos Engineering

**Test System Resilience:**
```bash
# Kill random pods to test self-healing
kubectl delete pod --random --namespace=fraud-infra

# Network partition testing
kubectl run chaos-test --image=alpine -- sleep 3600
kubectl exec chaos-test -- sh -c "echo 'Chaos test'"
```

---

## Contributing

### Development Workflow

1. **Fork and Clone:**
   ```bash
   git clone https://github.com/your-username/fraud-detection-mlops.git
   cd fraud-detection-mlops
   ```

2. **Create Feature Branch:**
   ```bash
   git checkout -b feature/new-fraud-feature
   ```

3. **Make Changes:**
   - Follow code standards (Black, flake8)
   - Add tests for new functionality
   - Update documentation

4. **Test Locally:**
   ```bash
   make test
   make lint
   make build
   ```

5. **Submit PR:**
   - Clear description of changes
   - Link to related issues
   - Screenshots for UI changes

### Code Standards

**Python:**
```python
# Use type hints
def process_transaction(transaction: dict) -> FraudResult:
    # Function implementation
    pass

# Use dataclasses for data structures
@dataclass
class FraudResult:
    is_fraud: bool
    confidence: float
    risk_factors: List[str]
```

**Docker:**
```dockerfile
# Multi-stage builds for smaller images
FROM python:3.8-slim as builder
COPY requirements.txt .
RUN pip install --user -r requirements.txt

FROM python:3.8-slim
COPY --from=builder /root/.local /root/.local
COPY . .
CMD ["python", "app.py"]
```

### Testing Strategy

**Unit Tests:**
```python
def test_fraud_detection():
    # Arrange
    transaction = create_test_transaction(amount=1000, user_history=[])

    # Act
    result = detect_fraud(transaction)

    # Assert
    assert result.confidence > 0.8
    assert "high_amount" in result.risk_factors
```

**Integration Tests:**
```python
def test_full_pipeline():
    # Test end-to-end pipeline execution
    pipeline_result = run_pipeline("fraud-detection-pipeline")

    assert pipeline_result.status == "Succeeded"
    assert mlflow_get_metric("auc") > 0.8
```

---

## Additional Resources

### Books
- ["Building Machine Learning Pipelines"](https://www.oreilly.com/library/view/building-machine-learning/9781492053187/)
- ["Designing Data-Intensive Applications"](https://dataintensive.net/)
- ["Kubernetes Patterns"](https://www.redhat.com/cms/managed-files/cm-oreilly-kubernetes-patterns-ebook-f19824-201910-en.pdf)

### Online Courses
- [MLOps Zoomcamp](https://github.com/DataTalksClub/mlops-zoomcamp)
- [Kubernetes for ML](https://www.coursera.org/learn/kubernetes-for-ml)
- [Production ML Systems](https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops)

### Communities
- [Kubeflow Slack](https://kubeflow.slack.com/)
- [MLOps Community](https://mlops.community/)
- [Evidently AI Discord](https://discord.gg/xZkJgEd5Vx)

---

## Next Steps

Now that you understand the platform, here are advanced projects you can tackle:

1. **Add GPU Support** for deep learning fraud detection
2. **Implement Multi-Armed Bandit** for model selection
3. **Add Explainability** with SHAP values
4. **Create Custom Metrics** for business KPIs
5. **Implement Model Compression** for edge deployment

---

