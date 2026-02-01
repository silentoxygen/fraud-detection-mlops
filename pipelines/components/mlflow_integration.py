import os
import mlflow

def setup_mlflow():
    """
    Setup MLflow tracking for pipeline components.
    """
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow.fraud-infra.svc.cluster.local:5000")
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("fraud-detection-pipeline")

def log_params(run_name, params):
    """
    Log parameters to MLflow.
    """
    with mlflow.start_run(run_name=run_name):
        for key, value in params.items():
            mlflow.log_param(key, value)

def log_metrics(run_name, metrics):
    """
    Log metrics to MLflow.
    """
    with mlflow.start_run(run_name=run_name):
        for key, value in metrics.items():
            mlflow.log_metric(key, value)

def log_model(run_name, model, model_name="fraud-model"):
    """
    Log model to MLflow.
    """
    with mlflow.start_run(run_name=run_name):
        mlflow.sklearn.log_model(model, model_name)

def log_artifacts(run_name, artifact_path):
    """
    Log artifacts to MLflow.
    """
    with mlflow.start_run(run_name=run_name):
        mlflow.log_artifact(artifact_path)