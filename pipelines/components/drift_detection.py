import pandas as pd
import numpy as np
from evidently import ColumnMapping
from evidently.report import Report
from evidently.metrics import ColumnDriftMetric, DatasetDriftMetric
from evidently.metrics.data_drift import DataDriftTable
from evidently.metrics.data_drift import DatasetDriftMetric
from evidently.metrics.cat_target_drift import CatTargetDriftMetric
import mlflow
import os
import json
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway

def detect_drift(
    reference_data_path: str,
    current_data_path: str,
    predictions_path: str,
    drift_threshold: float = 0.05,
    prometheus_gateway: str = "prometheus-pushgateway.fraud-infra.svc.cluster.local:9091"
) -> str:
    """
    Detect data drift and prediction drift using Evidently AI.

    Args:
        reference_data_path: Path to reference (training) data
        current_data_path: Path to current (production) data
        predictions_path: Path to current predictions
        drift_threshold: Threshold for drift detection
        prometheus_gateway: Prometheus push gateway URL

    Returns:
        JSON string with drift results
    """

    # Setup MLflow
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow.fraud-infra.svc.cluster.local:5000")
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("drift-detection")

    with mlflow.start_run(run_name="drift-detection"):
        # Load data
        reference_df = pd.read_csv(reference_data_path)
        current_df = pd.read_csv(current_data_path)
        predictions_df = pd.read_csv(predictions_path)

        # Assume target column is 'is_fraud'
        target = 'is_fraud'

        # Column mapping for Evidently
        column_mapping = ColumnMapping()
        column_mapping.target = target
        column_mapping.prediction = 'prediction'  # Assume predictions have this column
        column_mapping.numerical_features = [col for col in reference_df.columns if col != target and reference_df[col].dtype in ['int64', 'float64']]
        column_mapping.categorical_features = [col for col in reference_df.columns if col != target and reference_df[col].dtype == 'object']

        # Data drift detection
        data_drift_report = Report(metrics=[DatasetDriftMetric()])
        data_drift_report.run(reference_data=reference_df, current_data=current_df, column_mapping=column_mapping)
        data_drift_result = data_drift_report.as_dict()

        # Prediction drift (if we have reference predictions)
        # For simplicity, assume we compare prediction distributions
        prediction_drift = False
        if 'prediction' in predictions_df.columns:
            # Simple check: compare mean predictions
            ref_pred_mean = reference_df[target].mean() if target in reference_df else 0.5
            curr_pred_mean = predictions_df['prediction'].mean()
            pred_drift_score = abs(curr_pred_mean - ref_pred_mean)
            prediction_drift = pred_drift_score > drift_threshold
        else:
            pred_drift_score = 0.0

        # Log to MLflow
        mlflow.log_metric("data_drift_score", data_drift_result['metrics'][0]['result']['drift_score'])
        mlflow.log_metric("prediction_drift_score", pred_drift_score)

        # Push to Prometheus
        registry = CollectorRegistry()
        data_drift_gauge = Gauge('drift_data_score', 'Data drift score', registry=registry)
        pred_drift_gauge = Gauge('drift_prediction_score', 'Prediction drift score', registry=registry)
        retrain_trigger = Gauge('retraining_triggered_total', 'Retraining triggered', registry=registry)

        data_drift_gauge.set(data_drift_result['metrics'][0]['result']['drift_score'])
        pred_drift_gauge.set(pred_drift_score)

        # Determine if retraining needed
        retraining_needed = data_drift_result['metrics'][0]['result']['dataset_drift'] or prediction_drift
        if retraining_needed:
            retrain_trigger.set(1)
            mlflow.log_param("retraining_triggered", True)
        else:
            retrain_trigger.set(0)
            mlflow.log_param("retraining_triggered", False)

        try:
            push_to_gateway(prometheus_gateway, job='drift-detection', registry=registry)
        except Exception as e:
            print(f"Failed to push to Prometheus: {e}")

        # Return results
        result = {
            "data_drift_detected": data_drift_result['metrics'][0]['result']['dataset_drift'],
            "data_drift_score": data_drift_result['metrics'][0]['result']['drift_score'],
            "prediction_drift_detected": prediction_drift,
            "prediction_drift_score": pred_drift_score,
            "retraining_needed": retraining_needed
        }

        mlflow.log_dict(result, "drift_results.json")

        return json.dumps(result)