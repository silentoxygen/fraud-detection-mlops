# ML Models

This directory contains all machine learning models, artifacts, and serving configurations for the fraud detection platform. Models are organized by their lifecycle stage and purpose.

## Directory Structure

```
models/
├── training/           # Model training code and configurations
├── inference/          # Model inference and preprocessing
├── serving/            # Model serving configurations
└── README.md          # This file
```

## Model Lifecycle

### Development Stage (`training/`)
**Purpose**: Model development, experimentation, and training

- **Algorithms**: RandomForest, XGBoost, Neural Networks
- **Features**: Hyperparameter tuning, cross-validation
- **Artifacts**: Trained models, evaluation metrics
- **Versioning**: MLflow experiment tracking

### Production Stage (`inference/`)
**Purpose**: Model inference, preprocessing, and prediction

- **Optimization**: Latency optimization, memory efficiency
- **Preprocessing**: Feature engineering for inference
- **Batch Processing**: High-throughput prediction pipelines
- **Real-time**: Low-latency single prediction serving

### Deployment Stage (`serving/`)
**Purpose**: Model deployment and serving infrastructure

- **KServe**: Model serving with auto-scaling
- **Canary Deployments**: A/B testing and gradual rollouts
- **Monitoring**: Prediction quality and performance metrics
- **Scaling**: HPA based on traffic patterns

## Model Architecture

### Fraud Detection Model

**Algorithm**: Random Forest Classifier
**Input Features**:
- Transaction amount (normalized)
- Merchant risk score
- User transaction velocity (24h)
- Geographic anomaly score
- Time-based patterns (hour, day of week)

**Output**: Fraud probability (0.0 - 1.0)

**Performance Targets**:
- AUC > 0.85
- Precision@80% Recall > 0.60
- Latency < 100ms
- Memory < 500MB

## Model Training

### Training Pipeline

```python
# From pipelines/components/train_model.py
def train_fraud_model(X_train, y_train, config):
    """
    Train fraud detection model with class imbalance handling.
    """

    # Handle class imbalance (fraud is ~1% of transactions)
    model = RandomForestClassifier(
        n_estimators=config['n_estimators'],
        max_depth=config['max_depth'],
        class_weight='balanced',  # Automatic weight adjustment
        random_state=42
    )

    # Train model
    model.fit(X_train, y_train)

    # Evaluate
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_pred_proba)

    return model, auc
```

### Hyperparameter Tuning

**Katib Configuration**:
```yaml
apiVersion: kubeflow.org/v1beta1
kind: Experiment
metadata:
  name: fraud-model-tuning
spec:
  objective:
    type: maximize
    goal: 0.85
    objectiveMetricName: auc
  algorithm:
    algorithmName: random
  parameters:
  - name: n_estimators
    parameterType: int
    feasibleSpace:
      min: 50
      max: 200
  - name: max_depth
    parameterType: int
    feasibleSpace:
      min: 5
      max: 20
```

## Model Inference

### Real-time Inference

**KServe Configuration**:
```yaml
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata:
  name: fraud-detection-model
spec:
  predictor:
    sklearn:
      storageUri: "s3://models/fraud-model/"
      resources:
        requests:
          memory: "1Gi"
          cpu: "500m"
        limits:
          memory: "2Gi"
          cpu: "1000m"
```

### Batch Inference

**Pipeline Component**:
```python
# From pipelines/components/batch_inference.py
def batch_predict(model_uri, input_data_path, output_path):
    """
    Perform batch predictions on large datasets.
    """

    # Load model
    model = mlflow.sklearn.load_model(model_uri)

    # Load data in chunks
    for chunk in pd.read_csv(input_data_path, chunksize=10000):
        # Preprocess
        features = preprocess_features(chunk)

        # Predict
        predictions = model.predict_proba(features)[:, 1]

        # Save results
        chunk['fraud_probability'] = predictions
        chunk.to_csv(output_path, mode='a', header=False)
```

## Model Monitoring

### Performance Metrics

**Classification Metrics**:
- **AUC-ROC**: Overall model discrimination ability
- **Precision@Recall**: Fraud detection effectiveness
- **False Positive Rate**: Alert volume control

**Operational Metrics**:
- **Latency**: P95 prediction time
- **Throughput**: Predictions per second
- **Error Rate**: Failed prediction percentage

### Drift Detection

**Data Drift**:
```python
# From pipelines/components/drift_detection.py
from evidently import ColumnMapping
from evidently.report import Report
from evidently.metrics import DatasetDriftMetric

def detect_data_drift(reference_data, current_data):
    report = Report(metrics=[DatasetDriftMetric()])
    report.run(reference_data=reference_data, current_data=current_data)

    drift_score = report.as_dict()['metrics'][0]['result']['drift_score']
    return drift_score > 0.1  # Threshold for retraining
```

**Prediction Drift**:
- Monitor prediction distribution changes
- Alert on significant shifts from training distribution
- Trigger model retraining when drift exceeds threshold

## Model Management

### Versioning Strategy

**Semantic Versioning**:
- **Major**: Breaking changes in input/output format
- **Minor**: Performance improvements, new features
- **Patch**: Bug fixes, small optimizations

**MLflow Model Registry**:
```python
# Register new model version
model_version = mlflow.register_model(
    model_uri=f"runs:/{run_id}/model",
    name="fraud-detection-model"
)

# Transition to staging
client = mlflow.tracking.MlflowClient()
client.transition_model_version_stage(
    name="fraud-detection-model",
    version=model_version.version,
    stage="Staging"
)
```

### Model Storage

**Artifacts Storage**:
- **Model binaries**: Pickle/joblib format
- **Metadata**: Model card, training parameters
- **Evaluation results**: Test metrics, confusion matrix
- **Lineage**: Data sources, preprocessing steps

## Model Deployment

### Canary Deployments

**Traffic Splitting**:
```yaml
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata:
  name: fraud-model
spec:
  predictor:
    canaryTrafficPercent: 20  # 20% to new model
    model:
      storageUri: "s3://models/fraud-model-v2/"
```

### A/B Testing

**Experiment Configuration**:
```yaml
# Split traffic between model versions
traffic:
  - tag: v1
    percent: 80
  - tag: v2
    percent: 20
```

### Rollback Strategy

**Automated Rollback**:
- Monitor key metrics post-deployment
- Rollback if performance degrades >5%
- Alert team for manual intervention
- Maintain previous version for quick rollback

## Model Evaluation

### Offline Evaluation

**Test Metrics**:
```python
def evaluate_model(model, X_test, y_test):
    """Comprehensive model evaluation"""

    # Predictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]

    # Classification metrics
    metrics = {
        'auc': roc_auc_score(y_test, y_pred_proba),
        'precision': precision_score(y_test, y_pred),
        'recall': recall_score(y_test, y_pred),
        'f1': f1_score(y_test, y_pred)
    }

    # Precision at different recall levels
    for recall_threshold in [0.8, 0.9, 0.95]:
        precision_at_recall = calculate_precision_at_recall(
            y_test, y_pred_proba, recall_threshold
        )
        metrics[f'precision_at_{int(recall_threshold*100)}_recall'] = precision_at_recall

    return metrics
```

### Online Evaluation

**Production Metrics**:
- **Model Performance**: AUC on production data
- **Business Metrics**: Fraud detection rate, false positive cost
- **Operational Metrics**: Latency, error rates

## 🔧 Model Optimization

### Performance Optimization

**Inference Optimization**:
- **Quantization**: Reduce model size and latency
- **Pruning**: Remove unnecessary parameters
- **Caching**: Cache frequent predictions
- **Batch processing**: Process multiple requests together

**Memory Optimization**:
- **Model compression**: Smaller model variants
- **Feature selection**: Reduce input dimensionality
- **Efficient data structures**: Optimize preprocessing

### Cost Optimization

**Resource Management**:
- **Auto-scaling**: Scale based on traffic
- **Spot instances**: Use cheaper compute for training
- **Model versioning**: Avoid storing duplicate models

## Model Governance

### Model Cards

**Required Information**:
```yaml
model_card = {
    "name": "Fraud Detection Model v2.1.0",
    "version": "2.1.0",
    "description": "Random Forest model for real-time fraud detection",
    "authors": ["ML Team"],
    "license": "MIT",
    "training_data": {
        "source": "s3://fraud-data/transactions/",
        "size": "10M transactions",
        "date_range": "2023-01-01 to 2023-12-31"
    },
    "performance": {
        "auc": 0.87,
        "precision_at_90_recall": 0.65
    },
    "limitations": [
        "Trained on US transactions only",
        "May not detect novel fraud patterns",
        "Requires feature engineering"
    ]
}
```

### Audit Trail

**Complete Lineage**:
- **Data sources**: Original data locations and versions
- **Preprocessing**: Feature engineering steps and parameters
- **Training**: Hyperparameters, random seeds, compute environment
- **Evaluation**: Test datasets, evaluation metrics
- **Deployment**: Serving configuration, traffic splits

## Model Documentation

### API Documentation

**Inference API**:
```python
# POST /v1/models/fraud-detection:predict
request = {
    "instances": [{
        "amount": 1000.0,
        "merchant_risk": 0.3,
        "user_velocity": 5,
        "geo_distance": 150.0,
        "hour_of_day": 14,
        "day_of_week": 2
    }]
}

response = {
    "predictions": [0.85],  # Fraud probability
    "model_version": "v2.1.0",
    "processing_time_ms": 45
}
```

### Model Maintenance

**Regular Tasks**:
- **Retraining**: Monthly model updates with new data
- **Performance monitoring**: Daily metric checks
- **Drift detection**: Continuous data quality monitoring
- **A/B testing**: Regular model comparison and updates

## Related Documentation

- [Pipeline Components](../pipelines/components/README.md)
- [Model Serving](../../docs/model-serving.md)
- [MLflow Documentation](https://mlflow.org/docs/latest/index.html)
- [KServe Documentation](https://kserve.github.io/website/)

This models directory provides a **complete ML lifecycle management** system, from development to production deployment with comprehensive monitoring and governance.