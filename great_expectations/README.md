# Data Validation with Great Expectations

This directory contains **Great Expectations** configurations for comprehensive data validation in the fraud detection MLOps platform. Great Expectations ensures data quality, consistency, and reliability throughout the ML pipeline.

## Directory Structure

```
great_expectations/
├── great_expectations.yml     # Main configuration
├── expectations/              # Expectation suites
│   ├── fraud_transaction_suite.json
│   └── user_behavior_suite.json
├── checkpoints/               # Validation checkpoints
│   ├── data_ingestion_checkpoint.yml
│   └── feature_validation_checkpoint.yml
└── README.md                  # This file
```

## Great Expectations Architecture

### Core Components

**Expectation Suites**: Collections of data quality checks
**Checkpoints**: Executable validation configurations
**Data Docs**: Generated documentation and reports
**Stores**: Backend storage for metadata and results

### Validation Flow

```
Raw Data → Expectation Suite → Checkpoint → Validation Results → Data Docs
```

## Configuration

### Main Config (`great_expectations.yml`)

```yaml
config_version: 3.0
template_name: fraud_detection
datasources:
  fraud_transactions:
    class_name: Datasource
    execution_engine:
      class_name: PandasExecutionEngine
    data_connectors:
      s3_connector:
        class_name: S3DataConnector
        bucket_name: fraud-data
        prefix: transactions/
        aws_region_name: us-east-1

stores:
  expectations_store:
    class_name: ExpectationsStore
    store_backend:
      class_name: TupleFilesystemStoreBackend
      base_directory: expectations/

  validations_store:
    class_name: ValidationsStore
    store_backend:
      class_name: TupleFilesystemStoreBackend
      base_directory: validations/

  checkpoint_store:
    class_name: CheckpointStore
    store_backend:
      class_name: TupleFilesystemStoreBackend
      base_directory: checkpoints/

data_docs_sites:
  local_site:
    class_name: SiteBuilder
    store_backend:
      class_name: TupleFilesystemStoreBackend
      base_directory: data_docs/local_site/
    site_index_builder:
      class_name: DefaultSiteIndexBuilder
```

## Expectation Suites

### Fraud Transaction Suite

**Purpose**: Validate raw transaction data quality

```json
{
  "expectation_suite_name": "fraud_transaction_suite",
  "expectations": [
    {
      "expectation_type": "expect_table_columns_to_match_ordered_list",
      "kwargs": {
        "column_list": ["user_id", "merchant_id", "amount", "timestamp", "is_fraud"]
      }
    },
    {
      "expectation_type": "expect_column_values_to_not_be_null",
      "kwargs": {
        "column": "user_id"
      }
    },
    {
      "expectation_type": "expect_column_values_to_be_between",
      "kwargs": {
        "column": "amount",
        "min_value": 0,
        "max_value": 10000
      }
    },
    {
      "expectation_type": "expect_column_values_to_be_in_set",
      "kwargs": {
        "column": "is_fraud",
        "value_set": [0, 1]
      }
    },
    {
      "expectation_type": "expect_column_proportion_of_unique_values_to_be_between",
      "kwargs": {
        "column": "is_fraud",
        "min_value": 0.005,
        "max_value": 0.05
      }
    }
  ]
}
```

### User Behavior Suite

**Purpose**: Validate user behavior features

```json
{
  "expectation_suite_name": "user_behavior_suite",
  "expectations": [
    {
      "expectation_type": "expect_column_values_to_be_of_type",
      "kwargs": {
        "column": "transaction_count_24h",
        "type_": "INTEGER"
      }
    },
    {
      "expectation_type": "expect_column_values_to_be_between",
      "kwargs": {
        "column": "avg_transaction_amount",
        "min_value": 0,
        "max_value": 5000
      }
    },
    {
      "expectation_type": "expect_column_stdev_to_be_between",
      "kwargs": {
        "column": "total_amount_24h",
        "min_value": 10,
        "max_value": 10000
      }
    }
  ]
}
```

## Validation Checkpoints

### Data Ingestion Checkpoint

**Purpose**: Validate raw data before processing

```yaml
name: data_ingestion_checkpoint
config_version: 1.0
template_name: fraud_detection
module_name: great_expectations.checkpoint
class_name: Checkpoint
run_name_template: "%Y%m%d-%H%M%S-data-ingestion"
expectation_suite_name: fraud_transaction_suite
batch_request:
  datasource_name: fraud_transactions
  data_connector_name: s3_connector
  data_asset_name: transactions
action_list:
  - name: store_validation_result
    action:
      class_name: StoreValidationResultAction
  - name: update_data_docs
    action:
      class_name: UpdateDataDocsAction
```

### Feature Validation Checkpoint

**Purpose**: Validate engineered features

```yaml
name: feature_validation_checkpoint
config_version: 1.0
template_name: fraud_detection
module_name: great_expectations.checkpoint
class_name: Checkpoint
run_name_template: "%Y%m%d-%H%M%S-feature-validation"
expectation_suite_name: user_behavior_suite
batch_request:
  datasource_name: fraud_features
  data_connector_name: s3_connector
  data_asset_name: user_features
action_list:
  - name: store_validation_result
    action:
      class_name: StoreValidationResultAction
  - name: update_data_docs
    action:
      class_name: UpdateDataDocsAction
  - name: send_slack_notification_on_failure
    action:
      class_name: SlackNotificationAction
      slack_webhook: ${SLACK_WEBHOOK}
      notify_on: failure
```

## Running Validations

### Command Line

```bash
# Run specific checkpoint
great_expectations checkpoint run data_ingestion_checkpoint

# Run with custom batch
great_expectations checkpoint run feature_validation_checkpoint \
  --batch-request '{"datasource_name": "fraud_features", "data_asset_name": "user_features_20231201"}'

# List available checkpoints
great_expectations checkpoint list
```

### Programmatic Execution

```python
# From pipelines/components/great_expectations_validation.py
import great_expectations as ge
from great_expectations.checkpoint.types.checkpoint_result import CheckpointResult

def validate_fraud_data(data_path: str, suite_name: str) -> CheckpointResult:
    """Validate data using Great Expectations"""

    # Load context
    context = ge.get_context()

    # Create batch request
    batch_request = {
        "datasource_name": "fraud_transactions",
        "data_connector_name": "s3_connector",
        "data_asset_name": data_path.split("/")[-1]
    }

    # Run checkpoint
    result = context.run_checkpoint(
        checkpoint_name="data_ingestion_checkpoint",
        validations=[{
            "batch_request": batch_request,
            "expectation_suite_name": suite_name
        }]
    )

    if not result.success:
        raise ValueError(f"Data validation failed: {result.run_results}")

    return result
```

### Integration with Pipelines

```python
# Kubeflow pipeline integration
@dsl.pipeline(name="fraud-detection-pipeline")
def fraud_detection_pipeline(data_path):
    # Data validation step
    validation_task = validate_op(data_path)

    # Only proceed if validation passes
    with dsl.Condition(validation_task.outputs["success"] == True):
        training_task = train_op(validation_task.outputs["validated_data"])
```

## Data Quality Metrics

### Validation Results

```python
# Extract validation metrics
def get_validation_metrics(result: CheckpointResult) -> dict:
    """Extract key metrics from validation results"""

    metrics = {
        "total_expectations": 0,
        "successful_expectations": 0,
        "failed_expectations": 0,
        "success_rate": 0.0
    }

    for validation_result in result.run_results.values():
        run_result = validation_result["validation_result"]

        for expectation_result in run_result["results"]:
            metrics["total_expectations"] += 1

            if expectation_result["success"]:
                metrics["successful_expectations"] += 1
            else:
                metrics["failed_expectations"] += 1

    if metrics["total_expectations"] > 0:
        metrics["success_rate"] = metrics["successful_expectations"] / metrics["total_expectations"]

    return metrics
```

### Quality Dashboard

**Key Metrics to Monitor**:
- **Validation Success Rate**: Percentage of passing expectations
- **Data Completeness**: Null value percentages
- **Data Consistency**: Distribution checks
- **Schema Compliance**: Column presence and types

## Common Expectations

### Table-Level Expectations

```json
{
  "expectation_type": "expect_table_row_count_to_be_between",
  "kwargs": {
    "min_value": 1000,
    "max_value": 1000000
  }
},
{
  "expectation_type": "expect_table_columns_to_match_set",
  "kwargs": {
    "column_set": ["user_id", "amount", "timestamp"],
    "exact_match": true
  }
}
```

### Column-Level Expectations

```json
{
  "expectation_type": "expect_column_values_to_not_be_null",
  "kwargs": {
    "column": "user_id",
    "mostly": 0.99
  }
},
{
  "expectation_type": "expect_column_values_to_be_between",
  "kwargs": {
    "column": "amount",
    "min_value": 0,
    "max_value": 10000,
    "mostly": 0.95
  }
},
{
  "expectation_type": "expect_column_proportion_of_unique_values_to_be_between",
  "kwargs": {
    "column": "is_fraud",
    "min_value": 0.005,
    "max_value": 0.05
  }
}
```

### Distribution Expectations

```json
{
  "expectation_type": "expect_column_mean_to_be_between",
  "kwargs": {
    "column": "amount",
    "min_value": 50,
    "max_value": 500
  }
},
{
  "expectation_type": "expect_column_stdev_to_be_between",
  "kwargs": {
    "column": "amount",
    "min_value": 10,
    "max_value": 200
  }
}
```

## Failure Handling

### Validation Failure Actions

1. **Log Failure**: Record detailed failure information
2. **Alert Team**: Send notifications for critical failures
3. **Quarantine Data**: Move invalid data to quarantine location
4. **Stop Pipeline**: Prevent downstream processing of bad data

### Recovery Strategies

```python
# Handle validation failures gracefully
def handle_validation_failure(result: CheckpointResult, data_path: str):
    """Handle data validation failures"""

    if not result.success:
        # Log detailed failure information
        logger.error(f"Data validation failed for {data_path}")
        logger.error(f"Failed expectations: {get_failed_expectations(result)}")

        # Move data to quarantine
        quarantine_path = move_to_quarantine(data_path)

        # Send alert
        send_alert("Data validation failed", {
            "data_path": data_path,
            "quarantine_path": quarantine_path,
            "failure_details": result.run_results
        })

        # Stop pipeline execution
        raise DataValidationError(f"Data validation failed for {data_path}")
```

## Data Documentation

### Data Docs Generation

```bash
# Build data documentation
great_expectations docs build

# Serve documentation locally
great_expectations docs serve
```

### Documentation Content

- **Expectation Suites**: Detailed expectation definitions
- **Validation Results**: Historical validation runs
- **Data Profiles**: Statistical summaries of datasets
- **Profiling Results**: Automated data profiling

## Development Workflow

### Creating New Expectations

1. **Explore Data**: Use Great Expectations to profile data
2. **Define Expectations**: Create expectation suite based on profiling
3. **Test Expectations**: Run validations on sample data
4. **Create Checkpoint**: Configure validation checkpoint
5. **Integrate Pipeline**: Add validation to ML pipeline

### Expectation Development

```bash
# Initialize Great Expectations project
great_expectations init

# Create expectation suite
great_expectations suite new

# Edit expectations interactively
great_expectations suite edit fraud_transaction_suite

# Test expectations
great_expectations checkpoint run data_ingestion_checkpoint
```

## Best Practices

### Expectation Design
1. **Business Logic**: Base expectations on business rules
2. **Statistical Relevance**: Use appropriate statistical thresholds
3. **Actionable Failures**: Design expectations that require action when failed
4. **Progressive Validation**: Start with basic checks, add complexity over time

### Performance Considerations
1. **Sampling**: Use sampling for large datasets
2. **Caching**: Cache validation results when appropriate
3. **Parallelization**: Run validations in parallel when possible
4. **Resource Limits**: Set appropriate timeouts and resource limits

### Maintenance
1. **Regular Updates**: Update expectations as data evolves
2. **Version Control**: Keep expectations in version control
3. **Documentation**: Document expectation purposes and thresholds
4. **Monitoring**: Monitor validation success rates over time

## Troubleshooting

### Common Issues

1. **Expectation Not Met**
   ```bash
   # Check expectation details
   great_expectations expectation list

   # Run specific expectation
   great_expectations checkpoint run --expectation-suite-name fraud_transaction_suite
   ```

2. **Data Source Issues**
   ```bash
   # Test data source connection
   great_expectations datasource test

   # Check data connector configuration
   great_expectations datasource list
   ```

3. **Performance Problems**
   ```bash
   # Profile validation performance
   time great_expectations checkpoint run data_ingestion_checkpoint

   # Use sampling for large datasets
   # Add "mostly" parameter to expectations
   ```

### Debug Commands

```bash
# List all suites
great_expectations suite list

# List checkpoints
great_expectations checkpoint list

# View validation history
great_expectations validation list

# Clean up old results
great_expectations validation delete --validation-result-id <id>
```

## Related Documentation

- [Great Expectations Documentation](https://docs.greatexpectations.io/)
- [Data Pipeline Components](../pipelines/components/README.md)
- [Data Quality Monitoring](../../docs/data-quality-monitoring.md)

Great Expectations provides **automated, comprehensive data validation** that ensures ML model reliability by catching data quality issues before they impact model performance or business decisions.