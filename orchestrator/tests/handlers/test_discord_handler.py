"""Tests for Discord handler."""
import json
import pytest
from unittest.mock import Mock, patch
from moto import mock_aws
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../app'))

import discord_handler


@pytest.mark.unit
def test_lambda_handler_ping():
    """Test Discord PING/PONG verification."""
    event = {
        "body": json.dumps({"type": 1})
    }
    
    response = discord_handler.lambda_handler(event, None)
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["type"] == 1


@pytest.mark.unit
@mock_aws
def test_lambda_handler_plan_command(dynamodb_table, aws_credentials):
    """Test /plan command."""
    event = {
        "body": json.dumps({
            "type": 2,
            "data": {
                "name": "plan",
                "options": [{"name": "description", "value": "Test task"}]
            }
        })
    }
    
    with patch.dict(os.environ, {"RUN_STORE_TABLE": "test-runs"}):
        # Reinitialize run_store with test table
        from services.run_store import RunStore
        discord_handler.run_store = RunStore("test-runs")
        
        response = discord_handler.lambda_handler(event, None)
        
        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["type"] == 4
        assert "Created plan" in body["data"]["content"]


@pytest.mark.unit
@mock_aws
def test_lambda_handler_status_command_no_run_id(dynamodb_table, aws_credentials):
    """Test /status command without run_id."""
    event = {
        "body": json.dumps({
            "type": 2,
            "data": {
                "name": "status",
                "options": []
            }
        })
    }
    
    with patch.dict(os.environ, {"RUN_STORE_TABLE": "test-runs"}):
        from services.run_store import RunStore
        discord_handler.run_store = RunStore("test-runs")
        
        response = discord_handler.lambda_handler(event, None)
        
        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["type"] == 4


@pytest.mark.unit
def test_lambda_handler_unknown_command():
    """Test unknown command."""
    event = {
        "body": json.dumps({
            "type": 2,
            "data": {
                "name": "unknown",
                "options": []
            }
        })
    }
    
    response = discord_handler.lambda_handler(event, None)
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Unknown command" in body["data"]["content"]


@pytest.mark.unit
def test_lambda_handler_invalid_json():
    """Test handling of invalid JSON."""
    event = {
        "body": "invalid json"
    }
    
    response = discord_handler.lambda_handler(event, None)
    
    assert response["statusCode"] == 500


@pytest.mark.unit
def test_handle_plan_command_no_description():
    """Test /plan command without description."""
    response = discord_handler.handle_plan_command({})
    
    assert response["type"] == 4
    assert "Please provide a task description" in response["data"]["content"]


@pytest.mark.unit
@mock_aws
def test_handle_approve_command_not_found(dynamodb_table, aws_credentials):
    """Test /approve command with non-existent run."""
    from services.run_store import RunStore
    discord_handler.run_store = RunStore("test-runs")
    
    response = discord_handler.handle_approve_command({"run_id": "run-nonexistent"})
    
    assert response["type"] == 4
    assert "not found" in response["data"]["content"]


@pytest.mark.unit
@mock_aws
def test_handle_ship_command_not_found(dynamodb_table, aws_credentials):
    """Test /ship command with non-existent run."""
    from services.run_store import RunStore
    discord_handler.run_store = RunStore("test-runs")
    
    response = discord_handler.handle_ship_command({"run_id": "run-nonexistent"})
    
    assert response["type"] == 4
    assert "not found" in response["data"]["content"]
