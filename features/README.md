# Feature Store

This directory contains the **Feast feature store** configuration and management for the fraud detection platform. Feature stores provide centralized feature management, serving, and versioning for machine learning applications.

## Directory Structure

```
features/
├── feast/              # Feast feature store configuration
│   ├── feature_store.yaml     # Feature store configuration
│   ├── feature_definitions.py # Feature definitions
│   └── data_sources.py        # Data source configurations
└── README.md          # This file
```

## Feature Store Architecture

### Feast Components

**Feast Core**: Central feature registry and metadata management
**Online Store**: Low-latency feature serving (Redis)
**Offline Store**: Historical feature storage (Parquet/S3)
**Feature Server**: REST API for feature retrieval

### Data Flow

```
Raw Data → Feature Engineering → Feature Store → ML Models
    ↓              ↓                    ↓            ↓
PostgreSQL    Feast Definitions    Redis/Parquet   Training/Inference
```

## Feature Store Configuration

### Feature Store YAML (`feast/feature_store.yaml`)

```yaml
project: fraud_detection
registry: s3://feast-registry/fraud_detection.db
provider: local
online_store:
  type: redis
  connection_string: redis://redis.fraud-infra.svc.cluster.local:6379
offline_store:
  type: file
  file_format:
    parquet_format:
      enabled: true
  path: s3://feast-offline/fraud_detection
entity_key_serialization_version: 2
```

### Feature Definitions (`feast/feature_definitions.py`)

```python
from feast import Entity, Feature, FeatureView, ValueType
from feast.infra.offline_stores.file import FileOfflineStore
from feast.infra.online_stores.redis import RedisOnlineStore
from datetime import timedelta

# Define entities
user = Entity(
    name="user_id",
    value_type=ValueType.STRING,
    description="Unique user identifier"
)

merchant = Entity(
    name="merchant_id",
    value_type=ValueType.STRING,
    description="Unique merchant identifier"
)

# User transaction features
user_transaction_features = FeatureView(
    name="user_transaction_features",
    entities=["user_id"],
    features=[
        Feature(name="transaction_count_24h", dtype=ValueType.INT64,
                description="Number of transactions in last 24 hours"),
        Feature(name="avg_transaction_amount", dtype=ValueType.FLOAT,
                description="Average transaction amount"),
        Feature(name="distinct_merchants_24h", dtype=ValueType.INT64,
                description="Number of distinct merchants in 24h"),
        Feature(name="total_amount_24h", dtype=ValueType.FLOAT,
                description="Total transaction amount in 24h"),
    ],
    ttl=timedelta(days=1)  # Feature freshness
)

# Merchant risk features
merchant_features = FeatureView(
    name="merchant_features",
    entities=["merchant_id"],
    features=[
        Feature(name="fraud_rate", dtype=ValueType.FLOAT,
                description="Historical fraud rate for merchant"),
        Feature(name="avg_amount", dtype=ValueType.FLOAT,
                description="Average transaction amount"),
        Feature(name="transaction_volume", dtype=ValueType.INT64,
                description="Total transaction count"),
        Feature(name="category_risk", dtype=ValueType.FLOAT,
                description="Risk score by merchant category"),
    ],
    ttl=timedelta(days=7)
)

# Transaction features
transaction_features = FeatureView(
    name="transaction_features",
    entities=["user_id", "merchant_id"],
    features=[
        Feature(name="amount_zscore", dtype=ValueType.FLOAT,
                description="Z-score of transaction amount"),
        Feature(name="time_since_last_tx", dtype=ValueType.INT64,
                description="Seconds since last transaction"),
        Feature(name="merchant_fraud_ratio", dtype=ValueType.FLOAT,
                description="Merchant's fraud ratio"),
        Feature(name="user_merchant_tx_count", dtype=ValueType.INT64,
                description="User's transaction count with this merchant"),
    ],
    ttl=timedelta(hours=1)
)
```

## Feature Engineering

### Feature Categories

#### 1. **User Behavior Features**
- Transaction velocity (count per time window)
- Spending patterns (averages, totals)
- Geographic consistency
- Device fingerprinting

#### 2. **Merchant Risk Features**
- Historical fraud rates
- Transaction volumes
- Category-based risk scores
- Geographic risk patterns

#### 3. **Transaction Features**
- Amount anomalies (z-scores)
- Time-based patterns
- Peer group analysis
- Velocity checks

### Feature Computation

```python
# Example feature computation
def compute_user_features(transactions_df, user_id, window_days=1):
    """Compute user behavior features"""

    # Filter user's recent transactions
    user_tx = transactions_df[
        (transactions_df['user_id'] == user_id) &
        (transactions_df['timestamp'] >= pd.Timestamp.now() - pd.Timedelta(days=window_days))
    ]

    features = {
        'transaction_count_24h': len(user_tx),
        'avg_transaction_amount': user_tx['amount'].mean(),
        'distinct_merchants_24h': user_tx['merchant_id'].nunique(),
        'total_amount_24h': user_tx['amount'].sum(),
        'max_amount_24h': user_tx['amount'].max(),
        'std_amount_24h': user_tx['amount'].std(),
    }

    return features
```

## Feature Serving

### Online Serving (Real-time)

```python
# Real-time feature retrieval
from feast import FeatureStore

store = FeatureStore(repo_path="./features/feast")

# Get online features for inference
feature_refs = [
    "user_transaction_features:transaction_count_24h",
    "user_transaction_features:avg_transaction_amount",
    "merchant_features:fraud_rate"
]

online_features = store.get_online_features(
    features=feature_refs,
    entity_rows=[
        {"user_id": "user_123", "merchant_id": "merchant_456"}
    ]
).to_dict()

# Use in model prediction
user_features = online_features[0]
prediction = model.predict_proba([user_features])[0]
```

### Offline Serving (Batch)

```python
# Historical feature retrieval for training
from feast.infra.offline_stores.file import FileOfflineStore

# Define entity dataframe (what you want features for)
entity_df = pd.DataFrame({
    "user_id": ["user_123", "user_456"],
    "merchant_id": ["merchant_456", "merchant_789"],
    "event_timestamp": [pd.Timestamp.now(), pd.Timestamp.now()]
})

# Get historical features
training_df = store.get_historical_features(
    entity_df=entity_df,
    features=feature_refs
).to_df()

# Join with labels for training
training_data = training_df.merge(labels_df, on=["user_id", "merchant_id"])
```

## Feature Pipeline

### Materialization

**Online Materialization**: Keep online store updated with latest features

```bash
# Materialize features to online store
feast materialize 2023-01-01T00:00:00 2023-01-02T00:00:00

# Incremental materialization
feast materialize-incremental 2023-01-02T00:00:00
```

### Data Sources

```python
# Configure data sources
from feast.data_source import FileSource

transaction_source = FileSource(
    path="s3://fraud-data/transactions/",
    file_format=ParquetFormat(),
    event_timestamp_column="timestamp",
    created_timestamp_column="created_at"
)
```

## Feature Monitoring

### Feature Quality Metrics

```python
# Monitor feature freshness
def check_feature_freshness(feature_view, max_age_hours=24):
    """Check if features are fresh"""

    # Get latest feature timestamp
    latest_timestamp = get_latest_feature_timestamp(feature_view)

    # Check age
    age_hours = (pd.Timestamp.now() - latest_timestamp).total_seconds() / 3600

    if age_hours > max_age_hours:
        alert_feature_stale(feature_view.name, age_hours)

    return age_hours
```

### Feature Drift Detection

```python
# Detect feature distribution changes
from evidently import ColumnMapping
from evidently.report import Report
from evidently.metrics import DatasetDriftMetric

def detect_feature_drift(reference_data, current_data, features):
    """Detect drift in feature distributions"""

    report = Report(metrics=[DatasetDriftMetric()])
    report.run(
        reference_data=reference_data[features],
        current_data=current_data[features]
    )

    drift_score = report.as_dict()['metrics'][0]['result']['drift_score']
    return drift_score
```

## Feature Management

### Feature Registry

```bash
# List all feature views
feast feature-views list

# Describe specific feature view
feast feature-views describe user_transaction_features

# List entities
feast entities list
```

### Feature Versioning

```python
# Version feature definitions
user_features_v2 = FeatureView(
    name="user_transaction_features_v2",
    entities=["user_id"],
    features=[
        # Existing features
        Feature(name="transaction_count_24h", dtype=ValueType.INT64),
        # New features
        Feature(name="transaction_count_1h", dtype=ValueType.INT64),
        Feature(name="amount_trend", dtype=ValueType.FLOAT),
    ],
    ttl=timedelta(days=1)
)
```

## Feature Development Workflow

### 1. Define Features
- Identify useful features for fraud detection
- Define feature computation logic
- Create feature view definitions

### 2. Test Features
- Compute features on sample data
- Validate feature quality and distributions
- Test feature serving performance

### 3. Deploy Features
- Apply feature definitions to registry
- Materialize features to online store
- Update ML pipelines to use new features

### 4. Monitor Features
- Track feature freshness and quality
- Monitor for feature drift
- Update features based on model performance

## Feature Store Benefits

### For Data Scientists
- **Feature Reusability**: Use same features across models
- **Feature Discovery**: Browse available features
- **Point-in-Time Correctness**: Ensure training/serving consistency

### For ML Engineers
- **Serving Consistency**: Same features for training and inference
- **Performance**: Optimized online/offline serving
- **Scalability**: Handle high-throughput feature serving

### For Organizations
- **Governance**: Centralized feature definitions and ownership
- **Compliance**: Audit trails for feature usage
- **Collaboration**: Shared feature repository across teams

## Troubleshooting

### Common Issues

1. **Feature Not Found**
   ```bash
   # Check feature registry
   feast feature-views list

   # Verify feature definitions
   feast feature-views describe <feature_view>
   ```

2. **Stale Features**
   ```bash
   # Check materialization status
   feast materialize-incremental $(date -u +%Y-%m-%dT%H:%M:%S)

   # Verify online store
   feast get-online-features --feature-refs user_transaction_features:transaction_count_24h
   ```

3. **Performance Issues**
   ```bash
   # Check online store performance
   # Monitor Redis metrics
   kubectl top pods -n fraud-infra | grep redis
   ```

### Debug Commands

```bash
# Validate feature store configuration
feast validate-config

# Check registry health
feast registry-health

# List online features
feast get-online-features --feature-refs user_transaction_features:transaction_count_24h

# Test offline feature retrieval
feast get-historical-features --feature-refs user_transaction_features:transaction_count_24h
```

## Best Practices

### Feature Engineering
1. **Domain Knowledge**: Work with domain experts
2. **Feature Importance**: Focus on predictive features
3. **Computational Efficiency**: Balance complexity and performance
4. **Data Quality**: Ensure feature data is clean and reliable

### Feature Store Usage
1. **Version Control**: Keep feature definitions in Git
2. **Testing**: Test features before production use
3. **Documentation**: Document feature meanings and usage
4. **Monitoring**: Monitor feature quality and freshness

### Performance Optimization
1. **Materialization Strategy**: Choose appropriate TTL values
2. **Indexing**: Optimize entity keys for fast lookup
3. **Caching**: Use appropriate caching strategies
4. **Batch Operations**: Prefer batch operations for efficiency

## 🔗 Related Documentation

- [Feast Documentation](https://docs.feast.dev/)
- [Feature Engineering Guide](../../docs/feature-engineering.md)
- [Data Pipeline Components](../pipelines/components/README.md)

The feature store provides a **centralized, governed, and scalable** solution for managing ML features, ensuring consistency between training and serving while enabling feature reuse across the organization.