from kfp import dsl, compiler
from kfp.components import create_component_from_func
import os

# Import component functions
from components.drift_detection import detect_drift
from components.trigger_retraining import trigger_pipeline

# Create components
drift_op = create_component_from_func(
    func=detect_drift,
    base_image="python:3.8",
    packages_to_install=["pandas", "evidently", "mlflow", "prometheus-client"]
)

trigger_op = create_component_from_func(
    func=trigger_pipeline,
    base_image="python:3.8",
    packages_to_install=["requests", "kfp"]
)

@dsl.pipeline(
    name="fraud-monitoring-pipeline",
    description="Monitoring pipeline for drift detection and retraining triggers"
)
def fraud_monitoring_pipeline(
    reference_data_path: str = "s3://fraud-data/reference_data.csv",
    current_data_path: str = "s3://fraud-data/current_data.csv",
    predictions_path: str = "s3://fraud-data/current_predictions.csv",
    drift_threshold: float = 0.05
):
    # Set pipeline-level settings
    dsl.get_pipeline_conf().set_ttl_seconds_after_finished(300)

    # Detect drift
    drift_task = drift_op(
        reference_data_path=reference_data_path,
        current_data_path=current_data_path,
        predictions_path=predictions_path,
        drift_threshold=drift_threshold
    )

    # Trigger retraining if needed
    trigger_task = trigger_op(
        drift_results=drift_task.output
    )

if __name__ == "__main__":
    # Compile pipeline
    compiler.Compiler().compile(
        fraud_monitoring_pipeline,
        "fraud_monitoring_pipeline.yaml"
    )
    print("Monitoring pipeline compiled to fraud_monitoring_pipeline.yaml")