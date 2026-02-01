from feast import FeatureStore
import pandas as pd
import os

def get_features_from_feast(user_ids, timestamps):
    """
    Retrieve features from Feast online store.
    """
    os.environ["AWS_ACCESS_KEY_ID"] = "minioadmin"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "minioadmin"
    os.environ["AWS_ENDPOINT_URL"] = "http://minio.fraud-infra.svc.cluster.local:9000"

    store = FeatureStore(repo_path="features/feast")

    # Get online features
    features = store.get_online_features(
        features=[
            "transaction_features:amount",
            "transaction_features:count_24h",
            "transaction_features:merchant_risk",
            "transaction_features:geo_distance",
        ],
        entity_rows=[{"user_id": uid} for uid in user_ids],
    ).to_df()

    return features

def ingest_features_to_feast(df):
    """
    Ingest computed features into Feast.
    """
    os.environ["AWS_ACCESS_KEY_ID"] = "minioadmin"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "minioadmin"
    os.environ["AWS_ENDPOINT_URL"] = "http://minio.fraud-infra.svc.cluster.local:9000"

    store = FeatureStore(repo_path="features/feast")

    # Push features to offline store
    store.push_features_to_offline_store("transaction_features", df)

    print("Features ingested to Feast")