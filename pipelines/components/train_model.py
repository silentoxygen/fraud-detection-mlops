import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
import mlflow
import mlflow.sklearn
import os
import joblib

def train_model(
    df_path: str,
    n_estimators: int = 100,
    max_depth: int = 10,
    test_size: float = 0.2,
    random_state: int = 42
) -> str:
    """
    Train a fraud detection model using Random Forest.

    Args:
        df_path: Path to the features DataFrame
        n_estimators: Number of trees in the forest
        max_depth: Maximum depth of the trees
        test_size: Fraction of data for testing
        random_state: Random state for reproducibility

    Returns:
        Path to saved model
    """

    # Setup MLflow
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow.fraud-infra.svc.cluster.local:5000")
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("fraud-detection-training")

    with mlflow.start_run():
        # Load data
        df = pd.read_csv(df_path)

        # Assume target column is 'is_fraud'
        target = 'is_fraud'
        features = [col for col in df.columns if col != target]

        X = df[features]
        y = df[target]

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        # Train model
        model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=-1
        )

        model.fit(X_train, y_train)

        # Evaluate on test set
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        auc_score = roc_auc_score(y_test, y_pred_proba)

        # Log parameters and metrics
        mlflow.log_param("n_estimators", n_estimators)
        mlflow.log_param("max_depth", max_depth)
        mlflow.log_param("test_size", test_size)
        mlflow.log_metric("test_auc", auc_score)

        # Log feature importance
        feature_importance = dict(zip(features, model.feature_importances_))
        mlflow.log_dict(feature_importance, "feature_importance.json")

        # Save model
        model_path = "/tmp/fraud_model.pkl"
        joblib.dump(model, model_path)

        # Log model to MLflow
        mlflow.sklearn.log_model(model, "fraud-model")

        return model_path