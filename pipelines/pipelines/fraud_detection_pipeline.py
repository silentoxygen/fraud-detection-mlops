from kfp import dsl, compiler
from kfp.components import create_component_from_func, InputPath, OutputPath
import os

# Import component functions (assuming they are defined)
from components.ingest_data import ingest_data
from components.great_expectations_validation import validate_fraud_data
from components.feast_integration import get_features_from_feast
from components.tune_model.tune_model import tune_model
from components.train_model import train_model  # Updated with MLflow
from components.evaluate_model import evaluate_model
from components.register_model import register_model
from components.deploy_model.deploy_model import deploy_model

# Create components
ingest_op = create_component_from_func(
    func=ingest_data,
    base_image="python:3.8",
    packages_to_install=["pandas", "minio"]
)

validate_op = create_component_from_func(
    func=validate_fraud_data,
    base_image="python:3.8",
    packages_to_install=["pandas", "great-expectations"]
)

build_features_op = create_component_from_func(
    func=get_features_from_feast,
    base_image="python:3.8",
    packages_to_install=["pandas", "feast"]
)

tune_op = create_component_from_func(
    func=tune_model,
    base_image="python:3.8",
    packages_to_install=["kfp", "kubeflow-katib"]
)

train_op = create_component_from_func(
    func=train_model,
    base_image="python:3.8",
    packages_to_install=["pandas", "scikit-learn", "mlflow", "joblib"]
)

evaluate_op = create_component_from_func(
    func=evaluate_model,
    base_image="python:3.8",
    packages_to_install=["pandas", "scikit-learn", "mlflow"]
)

register_op = create_component_from_func(
    func=register_model,
    base_image="python:3.8",
    packages_to_install=["mlflow"]
)

deploy_op = create_component_from_func(
    func=deploy_model,
    base_image="python:3.8",
    packages_to_install=["requests", "kubernetes"]
)

@dsl.pipeline(
    name="fraud-detection-pipeline",
    description="End-to-end fraud detection ML pipeline"
)
def fraud_detection_pipeline(
    data_path: str = "s3://fraud-data/transactions.csv",
    min_auc: float = 0.8
):
    # Set pipeline-level settings
    dsl.get_pipeline_conf().set_ttl_seconds_after_finished(300)
    dsl.get_pipeline_conf().set_parallelism(1)

    # Ingest data
    ingest_task = ingest_op(data_path)

    # Validate data
    validate_task = validate_op(ingest_task.output).set_retry(3)

    # Build features
    features_task = build_features_op(
        user_ids=validate_task.output,  # Assume output has user_ids
        timestamps=validate_task.output  # Assume timestamps
    )

    # Tune hyperparameters
    tune_task = tune_op(features_task.output)

    # Train model with best params
    train_task = train_op(
        df=features_task.output,
        n_estimators=tune_task.outputs["n_estimators"],
        max_depth=tune_task.outputs["max_depth"]
    ).set_memory_request("1G").set_cpu_request("500m")

    # Evaluate model
    evaluate_task = evaluate_op(
        model=train_task.output,
        X_test=features_task.output,
        y_test=features_task.output,
        threshold=min_auc
    )

    # Register model
    register_task = register_op(
        model_uri=train_task.output,
        name="fraud-model"
    )

    # Deploy model
    deploy_task = deploy_op(
        model_uri=register_task.output,
        model_name="fraud-model"
    )

    # Conditional deployment based on evaluation
    with dsl.Condition(evaluate_task.output >= min_auc):
        deploy_task

if __name__ == "__main__":
    # Compile pipeline
    compiler.Compiler().compile(
        fraud_detection_pipeline,
        "fraud_detection_pipeline.yaml"
    )
    print("Pipeline compiled to fraud_detection_pipeline.yaml")