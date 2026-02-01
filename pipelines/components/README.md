# 🔧 Pipeline Components

This directory contains the individual, containerized components that make up the fraud detection ML pipelines. Each component is designed to be **stateless**, **reusable**, and **independently deployable**.

## 📁 Directory Structure

```
components/
├── Dockerfile.*          # Container definitions (11 Dockerfiles)
├── *.py                 # Main component implementations
├── deploy_model/        # Model deployment utilities
├── tune_model/          # Hyperparameter tuning logic
└── README.md           # This file
```

## 🎯 Component Design Philosophy

### Principles
- **Single Responsibility**: Each component does one thing well
- **Stateless**: No persistent state between executions
- **Idempotent**: Can be run multiple times with same result
- **Observable**: Comprehensive logging and metrics
- **Testable**: Easy to unit test in isolation

### Interface Contract
```python
def component_function(
    input_path: InputPath(str),      # Kubeflow input parameter
    output_path: OutputPath(str),    # Kubeflow output parameter
    config: dict = {}               # Optional configuration
) -> NamedTuple:                     # Structured outputs
    """
    Component function with clear inputs/outputs.
    """
```

## 📊 Component Catalog

### 1. **Data Ingestion** (`ingest_data.py`)
**Purpose**: Generate synthetic fraud detection dataset with realistic patterns

**Key Features**:
- Synthetic transaction data generation
- Fraud pattern simulation (amount anomalies, velocity checks)
- MLflow lineage tracking
- Dataset statistics logging

**Inputs/Outputs**:
- **Input**: Data source path (optional)
- **Output**: Processed CSV file path
- **Artifacts**: Dataset statistics, data lineage

```python
# Key code snippet
def generate_fraud_dataset(n_samples=10000):
    """Generate realistic fraud detection data"""
    # Create base transaction patterns
    # Add fraud indicators (high amounts, unusual timing)
    # Inject fraud cases (1-2% of transactions)
    return df
```

### 2. **Data Validation** (`great_expectations_validation.py`)
**Purpose**: Ensure data quality before model training

**Key Features**:
- Schema validation
- Statistical distribution checks
- Missing value detection
- Custom fraud-specific validations

**Validation Rules**:
```python
expectations = [
    expect_column_to_exist("amount"),
    expect_column_values_to_be_between("amount", 0, 10000),
    expect_column_values_to_not_be_null("user_id"),
    expect_column_proportion_of_unique_values_to_be_between("is_fraud", 0.005, 0.05)
]
```

### 3. **Feature Engineering** (`feast_integration.py`)
**Purpose**: Create and manage fraud detection features

**Key Features**:
- Feature store integration (Feast)
- Real-time feature serving
- Historical feature retrieval
- Feature versioning

**Feature Types**:
- **Transaction Features**: Amount, merchant, timestamp
- **User Features**: Transaction velocity, spending patterns
- **Merchant Features**: Fraud rate, category risk
- **Temporal Features**: Hour of day, day of week

### 4. **Model Training** (`train_model.py`)
**Purpose**: Train fraud detection RandomForest model

**Key Features**:
- Class imbalance handling (SMOTE or class weights)
- Hyperparameter optimization
- Cross-validation
- MLflow experiment tracking

**Model Configuration**:
```python
model_config = {
    "model_type": "RandomForestClassifier",
    "n_estimators": 100,
    "max_depth": 10,
    "class_weight": "balanced",
    "random_state": 42
}
```

### 5. **Model Evaluation** (`evaluate_model.py`)
**Purpose**: Comprehensive model performance assessment

**Key Features**:
- AUC-ROC scoring
- Precision-Recall curves
- Confusion matrix analysis
- Fraud-specific metrics (Precision@Recall)

**Evaluation Metrics**:
```python
metrics = {
    "auc": roc_auc_score(y_true, y_pred_proba),
    "precision_at_80_recall": calculate_precision_at_recall(0.8),
    "precision_at_90_recall": calculate_precision_at_recall(0.9),
    "false_positive_rate": fp / (fp + tn)
}
```

### 6. **Model Registration** (`register_model.py`)
**Purpose**: Register trained models in MLflow Model Registry

**Key Features**:
- Model versioning
- Stage transitions (Development → Staging → Production)
- Audit logging
- Model metadata tracking

**Registry Workflow**:
```python
# Register model
model_version = mlflow.register_model(model_uri, "fraud-model")

# Transition to staging
client.transition_model_version_stage(
    name="fraud-model",
    version=model_version.version,
    stage="Staging"
)
```

### 7. **Model Deployment** (`deploy_model/`)
**Purpose**: Deploy models to production using KServe

**Key Features**:
- KServe InferenceService creation
- Canary deployment support
- Auto-scaling configuration
- Traffic splitting

**Deployment Config**:
```yaml
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata:
  name: fraud-model
spec:
  predictor:
    canaryTrafficPercent: 20  # A/B testing
    model:
      storageUri: "s3://models/fraud-model-v2"
```

### 8. **Drift Detection** (`drift_detection.py`)
**Purpose**: Monitor data and prediction drift using Evidently AI

**Key Features**:
- Data drift detection
- Prediction drift analysis
- Prometheus metrics export
- Automatic retraining triggers

**Drift Metrics**:
```python
drift_report = Report(metrics=[
    DatasetDriftMetric(),
    DatasetMissingValuesMetric(),
    ClassificationPerformanceMetric()
])
```

### 9. **Retraining Trigger** (`trigger_retraining.py`)
**Purpose**: Decide when to trigger model retraining

**Key Features**:
- Drift threshold monitoring
- Performance degradation detection
- Time-based retraining
- Pipeline trigger logic

**Trigger Conditions**:
```python
should_retrain = (
    data_drift_score > 0.1 or
    prediction_drift_score > 0.15 or
    time_since_last_train > timedelta(days=7) or
    accuracy_drop > 0.05
)
```

## 🐳 Containerization Strategy

### Multi-Stage Dockerfiles
```dockerfile
# Build stage
FROM python:3.8-slim as builder
RUN pip install --user -r requirements.txt

# Runtime stage
FROM python:3.8-slim
COPY --from=builder /root/.local /root/.local
COPY component.py .
ENTRYPOINT ["python", "component.py"]
```

### Image Optimization
- **Base Images**: `python:3.8-slim` for minimal size
- **Multi-stage Builds**: Separate build and runtime layers
- **Dependency Caching**: Efficient layer caching
- **Security**: Non-root user execution

## 🔄 Component Communication

### Data Flow
```
Component A → Output Artifact → Component B Input
```

### Artifact Storage
- **Intermediate Data**: Stored in pipeline PVC
- **Final Models**: MLflow Model Registry
- **Datasets**: MinIO object storage
- **Features**: Feast feature store

## 📊 Monitoring & Observability

### Metrics Exported
```python
# Prometheus metrics
processing_time = Histogram('component_processing_seconds', 'Processing time')
data_quality_score = Gauge('data_quality_score', 'Data quality metric')
model_performance = Gauge('model_auc', 'Model AUC score')
```

### Logging Standards
```python
import logging
logger = logging.getLogger(__name__)

logger.info("Component started", extra={"component": "train_model"})
logger.warning("Data quality issue detected", extra={"issue": "missing_values"})
```

## 🧪 Testing Strategy

### Unit Tests
```python
def test_ingest_data():
    # Test data generation
    result_path = ingest_data("/tmp/input", "/tmp/output")
    df = pd.read_csv(result_path)

    assert len(df) > 0
    assert "is_fraud" in df.columns
    assert df["is_fraud"].mean() < 0.05  # Fraud rate check
```

### Integration Tests
- Component-to-component data flow
- External service dependencies (MLflow, Feast)
- End-to-end pipeline testing

## 🚀 Component Development Workflow

### 1. Design Component
- Define inputs/outputs
- Specify success criteria
- Plan error handling

### 2. Implement Logic
- Write component function
- Add comprehensive logging
- Implement error handling

### 3. Containerize
- Create Dockerfile
- Test container locally
- Optimize image size

### 4. Test & Validate
- Unit tests
- Integration tests
- Performance benchmarking

### 5. Deploy
- Build and push image
- Update pipeline DAG
- Test in pipeline

## 📚 Component Dependencies

### Core Libraries
- **pandas**: Data manipulation
- **scikit-learn**: ML algorithms
- **MLflow**: Experiment tracking
- **Feast**: Feature store
- **Great Expectations**: Data validation

### Specialized Libraries
- **evidently**: Drift detection
- **prometheus-client**: Metrics export
- **kubernetes**: K8s API interactions

## 🔧 Troubleshooting

### Common Issues
1. **Import Errors**: Check Python path and dependencies
2. **File Not Found**: Verify input/output paths
3. **Memory Issues**: Monitor resource usage
4. **Network Timeouts**: Check service connectivity

### Debug Commands
```bash
# Check component logs
kubectl logs -n kubeflow <pipeline-pod>

# Inspect component container
docker run --rm -it component-image bash

# Test component locally
python component.py --input /data --output /results
```

## 📈 Performance Optimization

### Resource Management
- **Memory**: Monitor and limit container memory
- **CPU**: Configure appropriate CPU requests/limits
- **Storage**: Use efficient data formats (Parquet vs CSV)

### Parallelization
- **Data Parallel**: Process data chunks in parallel
- **Model Parallel**: Distribute large model training
- **Pipeline Parallel**: Run independent components concurrently

## 🔗 Related Documentation

- [Kubeflow Components Guide](https://www.kubeflow.org/docs/components/pipelines/sdk/component-development/)
- [MLflow Model Registry](https://mlflow.org/docs/latest/model-registry.html)
- [Feast Documentation](https://docs.feast.dev/)