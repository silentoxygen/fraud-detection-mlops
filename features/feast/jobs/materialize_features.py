#!/usr/bin/env python3

"""
Batch feature materialization job for Feast.
Runs periodically to materialize features from offline to online store.
"""

import os
from datetime import datetime, timedelta
from feast import FeatureStore

def materialize_features():
    # Initialize store
    store = FeatureStore(repo_path="features/feast")

    # Materialize features for the last 30 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)

    # Materialize specific feature views
    store.materialize(
        start_date=start_date,
        end_date=end_date,
        feature_views=["transaction_features"],
    )

    print(f"Materialized features from {start_date} to {end_date}")

if __name__ == "__main__":
    # Set environment for MinIO
    os.environ["AWS_ACCESS_KEY_ID"] = "minioadmin"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "minioadmin"
    os.environ["AWS_ENDPOINT_URL"] = "http://minio.fraud-infra.svc.cluster.local:9000"

    materialize_features()