import pandas as pd
import numpy as np
from minio import Minio
import os
from datetime import datetime, timedelta
import mlflow
import json

def ingest_data(
    data_path: str = "s3://fraud-data/transactions.csv",
    output_path: str = "/tmp/processed_data.csv"
) -> str:
    """
    Ingest and preprocess transaction data with lineage tracking.

    Args:
        data_path: Path to raw data (S3 or local)
        output_path: Path to save processed data

    Returns:
        Path to processed data
    """

    # Setup MLflow for lineage
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow.fraud-infra.svc.cluster.local:5000")
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("data-lineage")

    with mlflow.start_run(run_name="data-ingestion"):
        # Log input metadata
        mlflow.log_param("input_path", data_path)
        mlflow.log_param("ingestion_timestamp", datetime.utcnow().isoformat())

        # For demo, generate synthetic data if no real data
        if data_path.startswith("s3://"):
            # Parse S3 path
            bucket, key = data_path.replace("s3://", "").split("/", 1)

            # MinIO client
            minio_client = Minio(
                os.getenv("MINIO_ENDPOINT", "minio.fraud-infra.svc.cluster.local:9000"),
                access_key=os.getenv("MINIO_ACCESS_KEY", "minio"),
                secret_key=os.getenv("MINIO_SECRET_KEY", "minio123"),
                secure=False
            )

            # Download data
            minio_client.fget_object(bucket, key, "/tmp/raw_data.csv")
            df = pd.read_csv("/tmp/raw_data.csv")

            # Log data source
            mlflow.log_param("data_source", "s3")
            mlflow.log_param("bucket", bucket)
            mlflow.log_param("key", key)
        else:
            # Generate synthetic data
            np.random.seed(42)
            n_samples = 10000

            # Generate transaction data
            data = {
                'transaction_id': range(n_samples),
                'user_id': np.random.randint(1, 1000, n_samples),
                'amount': np.random.exponential(100, n_samples),
                'merchant_id': np.random.randint(1, 100, n_samples),
                'timestamp': [datetime.now() - timedelta(hours=np.random.randint(0, 24*30))
                             for _ in range(n_samples)],
                'location': np.random.choice(['US', 'EU', 'ASIA'], n_samples),
                'device_type': np.random.choice(['mobile', 'desktop', 'tablet'], n_samples),
            }

            df = pd.DataFrame(data)

            # Add fraud labels (synthetic)
            fraud_features = ['amount', 'merchant_id', 'location']
            fraud_score = df[fraud_features].apply(lambda x: hash(tuple(x)) % 1000 / 1000.0, axis=1)
            df['is_fraud'] = (fraud_score > 0.95).astype(int)  # 5% fraud rate

            # Log data generation
            mlflow.log_param("data_source", "synthetic")
            mlflow.log_param("n_samples", n_samples)
            mlflow.log_param("fraud_rate", 0.05)

        # Basic preprocessing
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek

        # Log dataset statistics
        dataset_stats = {
            "num_rows": len(df),
            "num_columns": len(df.columns),
            "columns": list(df.columns),
            "dtypes": df.dtypes.astype(str).to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "fraud_ratio": df['is_fraud'].mean() if 'is_fraud' in df.columns else 0
        }

        mlflow.log_dict(dataset_stats, "dataset_stats.json")
        mlflow.log_metric("dataset_size", len(df))

        # Save processed data
        df.to_csv(output_path, index=False)

        # Log output
        mlflow.log_param("output_path", output_path)
        mlflow.log_artifact(output_path, "processed_data")

        return output_path