# ML Pipelines

This directory contains the complete MLOps pipeline orchestration for the fraud detection platform using **Kubeflow Pipelines**.

## 📁 Directory Structure

```
pipelines/
├── components/           # Individual pipeline components
│   ├── Dockerfile.*      # Container definitions for each component
│   ├── *.py             # Component implementation files
│   └── */               # Component-specific directories
└── pipelines/           # Pipeline definitions and DAGs
```

## Pipeline Overview

The fraud detection platform implements two main pipelines:

### 1. **Fraud Detection Training Pipeline**
- **Purpose**: End-to-end model training and deployment
- **Components**: Data ingestion → Validation → Feature engineering → Training → Evaluation → Registration → Deployment
- **Trigger**: Manual or scheduled execution

### 2. **Fraud Monitoring Pipeline**
- **Purpose**: Continuous monitoring and drift detection
- **Components**: Data drift detection → Prediction drift analysis → Retraining triggers
- **Trigger**: Scheduled (hourly/daily) or event-driven

## 🔧 Key Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `ingest_data.py` | Data ingestion | Synthetic fraud data generation, MLflow lineage |
| `great_expectations_validation.py` | Data validation | Schema validation, statistical checks |
| `feast_integration.py` | Feature engineering | Feature store integration, online/offline features |
| `train_model.py` | Model training | RandomForest with hyperparameter tuning |
| `evaluate_model.py` | Model evaluation | AUC scoring, performance metrics |
| `register_model.py` | Model registry | MLflow registry with audit logging |
| `deploy_model/` | Model deployment | KServe deployment with canary support |
| `drift_detection.py` | Drift monitoring | Evidently AI integration, Prometheus metrics |

## Containerization

Each component is containerized with its own Dockerfile:

```dockerfile
# Example: Dockerfile.train
FROM python:3.8-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy component code
COPY train_model.py .

# Set entrypoint
ENTRYPOINT ["python", "train_model.py"]
```

## Pipeline Execution Flow

```mermaid
graph TD
    A[Data Ingestion] --> B[Data Validation]
    B --> C[Feature Engineering]
    C --> D[Model Training]
    D --> E[Model Evaluation]
    E --> F[Model Registration]
    F --> G[Model Deployment]

    H[Production Data] --> I[Drift Detection]
    I --> J[Retraining Trigger]
    J --> D
```

## Component Interfaces

All components follow a consistent interface pattern:

```python
def component_function(
    input_path: str,           # Input data/artifacts
    output_path: str,          # Output location
    config: dict = None        # Component configuration
) -> str:                      # Return output path
    """
    Component docstring explaining purpose and parameters.
    """
    # Implementation
    pass
```

## Dependencies

Components use these shared libraries:
- **MLflow**: Experiment tracking and model registry
- **Feast**: Feature store integration
- **Great Expectations**: Data validation
- **Evidently AI**: Drift detection
- **Prometheus**: Metrics export

## Running Pipelines

### Via Kubeflow UI
1. Access Kubeflow Pipelines UI
2. Upload pipeline YAML
3. Create experiment
4. Run pipeline with parameters

### Via Python SDK
```python
from kfp import Client

client = Client()
experiment = client.create_experiment("fraud-detection")
run = client.run_pipeline(
    experiment_id=experiment.id,
    job_name="fraud-training-run",
    pipeline_id=pipeline_id,
    params={"data_path": "s3://data/transactions.csv"}
)
```

## Monitoring & Logging

- **MLflow Tracking**: All experiments logged with parameters, metrics, and artifacts
- **Prometheus Metrics**: Custom ML metrics exported from components
- **Loki Logging**: Centralized logging for debugging and monitoring

## Development

### Adding New Components

1. **Create component file**: `new_component.py`
2. **Add Dockerfile**: `Dockerfile.new_component`
3. **Update pipeline DAG**: Modify pipeline definition
4. **Test locally**: Run component with sample data
5. **Containerize**: Build and push Docker image

### Component Testing

```python
def test_component():
    # Setup test data
    input_data = create_test_data()

    # Run component
    result = component_function(input_data, "/tmp/output")

    # Assertions
    assert result is not None
    assert os.path.exists(result)
```

## Related Documentation

- [Kubeflow Pipelines Documentation](https://www.kubeflow.org/docs/components/pipelines/)
- [MLflow Tracking](https://mlflow.org/docs/latest/tracking.html)
- [Component Development Guide](../docs/component-development.md)