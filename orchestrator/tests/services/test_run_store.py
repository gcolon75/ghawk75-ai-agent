"""Tests for run_store service."""
import pytest
from moto import mock_aws
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../app'))

from services.run_store import RunStore


@pytest.mark.unit
@mock_aws
def test_generate_run_id(aws_credentials):
    """Test run ID generation."""
    store = RunStore("test-runs")
    run_id = store.generate_run_id()
    
    assert run_id.startswith("run-")
    assert len(run_id) == 16  # "run-" + 12 hex chars


@pytest.mark.unit
@mock_aws
def test_create_run(dynamodb_table, aws_credentials):
    """Test creating a new run."""
    store = RunStore("test-runs")
    
    run_id = store.create_run(
        description="Test task",
        status="planning",
        metadata={"key": "value"}
    )
    
    assert run_id.startswith("run-")
    
    # Verify run was created
    run = store.get_run(run_id)
    assert run is not None
    assert run["description"] == "Test task"
    assert run["status"] == "planning"
    assert run["metadata"]["key"] == "value"


@pytest.mark.unit
@mock_aws
def test_get_run_not_found(dynamodb_table, aws_credentials):
    """Test getting non-existent run."""
    store = RunStore("test-runs")
    
    run = store.get_run("run-nonexistent")
    assert run is None


@pytest.mark.unit
@mock_aws
def test_update_run(dynamodb_table, aws_credentials):
    """Test updating a run."""
    store = RunStore("test-runs")
    
    # Create a run
    run_id = store.create_run(description="Test", status="planning")
    
    # Update status
    success = store.update_run(run_id, status="approved")
    assert success is True
    
    # Verify update
    run = store.get_run(run_id)
    assert run["status"] == "approved"


@pytest.mark.unit
@mock_aws
def test_list_active_runs(dynamodb_table, aws_credentials):
    """Test listing active runs."""
    store = RunStore("test-runs")
    
    # Create some runs
    run1 = store.create_run(description="Task 1", status="planning")
    run2 = store.create_run(description="Task 2", status="executing")
    run3 = store.create_run(description="Task 3", status="completed")
    
    # List active runs (should exclude completed)
    active = store.list_active_runs()
    active_ids = [r["run_id"] for r in active]
    
    assert run1 in active_ids
    assert run2 in active_ids
    assert run3 not in active_ids


@pytest.mark.unit
@mock_aws
def test_delete_run(dynamodb_table, aws_credentials):
    """Test deleting a run."""
    store = RunStore("test-runs")
    
    # Create a run
    run_id = store.create_run(description="Test", status="planning")
    
    # Delete it
    success = store.delete_run(run_id)
    assert success is True
    
    # Verify deletion
    run = store.get_run(run_id)
    assert run is None


@pytest.mark.unit
def test_run_store_no_table():
    """Test RunStore with no table configured."""
    store = RunStore(None)
    
    # Should handle gracefully
    run = store.get_run("test")
    assert run is None
    
    success = store.update_run("test", status="planning")
    assert success is False
