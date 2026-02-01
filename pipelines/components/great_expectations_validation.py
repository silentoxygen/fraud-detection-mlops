import great_expectations as ge
import pandas as pd
import json
import os

def validate_fraud_data(df):
    """
    Validate fraud transaction data with Great Expectations.
    Fails if validation fails.
    """
    # Initialize context
    context = ge.get_context()

    # Create validator
    validator = context.get_validator(
        datasource_name="pandas",
        data_connector_name="runtime",
        data_asset_name="fraud_transactions",
        batch_identifiers={"default_identifier_name": "default_identifier"},
        runtime_parameters={"batch_data": df}
    )

    # Add expectations programmatically (for production, load from suite)
    validator.expect_column_to_exist("user_id")
    validator.expect_column_to_exist("amount")
    validator.expect_column_to_exist("timestamp")
    validator.expect_column_values_to_not_be_null("user_id")
    validator.expect_column_values_to_not_be_null("amount")
    validator.expect_column_values_to_be_between("amount", 0.01, 10000)
    validator.expect_column_values_to_be_of_type("amount", "float")
    validator.expect_table_row_count_to_be_between(1, 1000000)

    # Validate
    results = validator.validate()

    if not results.success:
        print("Data validation failed:")
        for result in results.results:
            if not result.success:
                print(f"- {result.expectation_config.expectation_type}: {result.result}")
        raise ValueError("Data validation failed - stopping pipeline")

    print("Data validation passed")
    return df

def store_validation_results(results, path="validation_results.json"):
    """
    Store validation results for auditing.
    """
    with open(path, "w") as f:
        json.dump(results.to_json_dict(), f)