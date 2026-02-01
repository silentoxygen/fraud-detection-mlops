import pandas as pd
import numpy as np
from sklearn.metrics import roc_auc_score, classification_report, confusion_matrix
import mlflow
import os
import joblib

def evaluate_model(
    model_path: str,
    X_test_path: str,
    y_test_path: str,
    threshold: float = 0.8
) -> float:
    """
    Evaluate the trained model and check if it meets the AUC threshold.

    Args:
        model_path: Path to the trained model
        X_test_path: Path to test features
        y_test_path: Path to test labels
        threshold: Minimum AUC threshold

    Returns:
        AUC score (raises exception if below threshold)
    """

    # Setup MLflow
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow.fraud-infra.svc.cluster.local:5000")
    mlflow.set_tracking_uri(tracking_uri)

    # Load model and data
    model = joblib.load(model_path)
    X_test = pd.read_csv(X_test_path)
    y_test = pd.read_csv(y_test_path).values.ravel()

    # Make predictions
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    y_pred = (y_pred_proba >= 0.5).astype(int)

    # Calculate metrics
    auc_score = roc_auc_score(y_test, y_pred_proba)

    # Log detailed metrics
    with mlflow.start_run():
        mlflow.log_metric("auc_score", auc_score)
        mlflow.log_metric("precision", classification_report(y_test, y_pred, output_dict=True)['weighted avg']['precision'])
        mlflow.log_metric("recall", classification_report(y_test, y_pred, output_dict=True)['weighted avg']['recall'])
        mlflow.log_metric("f1_score", classification_report(y_test, y_pred, output_dict=True)['weighted avg']['f1-score'])

        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        mlflow.log_dict({
            "confusion_matrix": cm.tolist(),
            "true_negatives": int(cm[0, 0]),
            "false_positives": int(cm[0, 1]),
            "false_negatives": int(cm[1, 0]),
            "true_positives": int(cm[1, 1])
        }, "evaluation_metrics.json")

    # Check threshold
    if auc_score < threshold:
        raise ValueError(f"Model AUC {auc_score:.4f} is below threshold {threshold}")

    return auc_score