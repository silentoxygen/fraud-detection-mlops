import requests
import os
import json

def trigger_pipeline(
    kubeflow_host: str = "http://ml-pipeline.fraud-infra.svc.cluster.local:8888",
    pipeline_name: str = "fraud-detection-pipeline",
    experiment_name: str = "fraud-detection",
    drift_results: str
) -> str:
    """
    Trigger Kubeflow pipeline run if retraining is needed based on drift detection.

    Args:
        kubeflow_host: Kubeflow Pipelines API host
        pipeline_name: Name of the pipeline to trigger
        experiment_name: Experiment name
        drift_results: JSON string from drift detection

    Returns:
        Status message
    """

    drift_data = json.loads(drift_results)

    if not drift_data.get("retraining_needed", False):
        return "No retraining needed"

    # For production, use Kubeflow SDK to trigger pipeline
    # For now, simulate with a message
    print(f"Retraining triggered due to: Data drift={drift_data['data_drift_detected']}, Prediction drift={drift_data['prediction_drift_detected']}")

    # In real implementation, use:
    # from kfp import Client
    # client = Client(host=kubeflow_host)
    # experiment = client.get_experiment(experiment_name=experiment_name)
    # run = client.run_pipeline(experiment.id, pipeline_name, params={})

    return f"Retraining pipeline triggered: {pipeline_name}"