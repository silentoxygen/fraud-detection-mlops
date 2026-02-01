import mlflow
import os
import json
from datetime import datetime

def register_model(
    model_uri: str,
    name: str = "fraud-model",
    stage: str = "Staging"
) -> str:
    """
    Register model in MLflow Model Registry with audit logging.

    Args:
        model_uri: URI of the model to register
        name: Model name
        stage: Stage to transition to

    Returns:
        Registered model URI
    """

    # Setup MLflow
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow.fraud-infra.svc.cluster.local:5000")
    mlflow.set_tracking_uri(tracking_uri)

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
        "user": os.getenv("USER", "pipeline"),
        "source": "fraud-detection-pipeline"
    }

    # Log to MLflow
    with mlflow.start_run():
        mlflow.log_param("model_name", name)
        mlflow.log_param("model_version", model_version.version)
        mlflow.log_param("stage", stage)
        mlflow.log_param("registered_at", model_version.creation_timestamp)
        mlflow.log_dict(audit_entry, "audit_log.json")

    # Also log to file for centralized audit
    audit_file = "/tmp/model_audit.log"
    with open(audit_file, "a") as f:
        f.write(json.dumps(audit_entry) + "\n")

    registered_uri = f"models:/{name}/{stage}"
    return registered_uri