from feast import Entity, Feature, FeatureView, ValueType
from feast.infra.offline_stores.s3 import S3OfflineStore
from feast.infra.online_stores.redis import RedisOnlineStore
from datetime import timedelta
import pandas as pd

# Define entities
user = Entity(name="user_id", value_type=ValueType.STRING, description="User ID")

# Define features
transaction_amount = Feature(name="amount", dtype=ValueType.FLOAT)
transaction_count_24h = Feature(name="count_24h", dtype=ValueType.INT64)
merchant_risk = Feature(name="merchant_risk", dtype=ValueType.FLOAT)
geo_distance = Feature(name="geo_distance", dtype=ValueType.FLOAT)

# Feature view
transaction_features = FeatureView(
    name="transaction_features",
    entities=["user_id"],
    features=[
        transaction_amount,
        transaction_count_24h,
        merchant_risk,
        geo_distance,
    ],
    ttl=timedelta(days=30),
)

# Offline store config
offline_store = S3OfflineStore(
    bucket="feast-offline",
    endpoint="http://minio.fraud-infra.svc.cluster.local:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
)

# Online store config
online_store = RedisOnlineStore(
    host="redis.fraud-infra.svc.cluster.local",
    port=6379,
)

# Feast repo config
repo_config = {
    "project": "fraud_detection",
    "registry": "data/registry.db",
    "provider": "local",
    "offline_store": offline_store,
    "online_store": online_store,
    "entity_key_serialization_version": 2,
}