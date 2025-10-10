"""Pytest configuration and fixtures."""
import os
import pytest
from moto import mock_aws

# Set AWS credentials before any imports
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
os.environ["AWS_SECURITY_TOKEN"] = "testing"
os.environ["AWS_SESSION_TOKEN"] = "testing"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"


@pytest.fixture(scope="function")
def aws_credentials():
    """Mock AWS credentials for moto."""
    pass


@pytest.fixture(scope="function")
def dynamodb_table(aws_credentials):
    """Create a mock DynamoDB table."""
    with mock_aws():
        import boto3
        
        dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
        table = dynamodb.create_table(
            TableName="test-runs",
            KeySchema=[
                {"AttributeName": "run_id", "KeyType": "HASH"}
            ],
            AttributeDefinitions=[
                {"AttributeName": "run_id", "AttributeType": "S"},
                {"AttributeName": "created_at", "AttributeType": "N"}
            ],
            GlobalSecondaryIndexes=[
                {
                    "IndexName": "created_at-index",
                    "KeySchema": [
                        {"AttributeName": "created_at", "KeyType": "HASH"}
                    ],
                    "Projection": {"ProjectionType": "ALL"}
                }
            ],
            BillingMode="PAY_PER_REQUEST"
        )
        yield table


@pytest.fixture
def sample_run_data():
    """Sample run data for testing."""
    return {
        "run_id": "run-test123",
        "description": "Test task",
        "status": "planning",
        "created_at": 1234567890,
        "updated_at": 1234567890,
        "metadata": {}
    }


@pytest.fixture
def sample_discord_interaction():
    """Sample Discord interaction event."""
    return {
        "body": '{"type": 2, "data": {"name": "plan", "options": [{"name": "description", "value": "Test task"}]}}',
        "headers": {
            "x-signature-ed25519": "test_signature",
            "x-signature-timestamp": "1234567890"
        }
    }


@pytest.fixture
def sample_github_webhook():
    """Sample GitHub webhook event."""
    return {
        "body": '{"action": "opened", "pull_request": {"number": 1, "title": "Test PR"}}',
        "headers": {
            "x-hub-signature-256": "sha256=test_signature",
            "x-github-event": "pull_request"
        }
    }
