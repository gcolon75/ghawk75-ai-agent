"""Tests for orchestrator graph."""
import pytest
from unittest.mock import Mock
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../app'))

from orchestrator.graph import WorkflowState, OrchestratorGraph, plan_node, approval_node, execution_node, verification_node


@pytest.mark.unit
def test_workflow_state_initialization():
    """Test WorkflowState initialization."""
    state = WorkflowState(
        run_id="run-test123",
        description="Test task"
    )
    
    assert state.run_id == "run-test123"
    assert state.description == "Test task"
    assert state.plan is None
    assert state.approval_status == "pending"
    assert state.execution_result is None
    assert state.error is None
    assert state.metadata == {}


@pytest.mark.unit
def test_orchestrator_graph_initialization():
    """Test OrchestratorGraph initialization."""
    mock_run_store = Mock()
    graph = OrchestratorGraph(mock_run_store)
    
    assert graph.run_store == mock_run_store


@pytest.mark.unit
def test_orchestrator_graph_create_plan():
    """Test creating plan."""
    mock_run_store = Mock()
    mock_run_store.generate_run_id.return_value = "run-test123"
    mock_run_store.save_workflow_state.return_value = True
    
    graph = OrchestratorGraph(mock_run_store)
    
    state = graph.create_plan(description="Test daily task")
    
    assert state.run_id == "run-test123"
    assert state.description == "Test daily task"
    mock_run_store.save_workflow_state.assert_called_once()


@pytest.mark.unit
def test_orchestrator_graph_execute_plan():
    """Test executing a plan."""
    mock_run_store = Mock()
    
    # Create a state with approved status
    mock_state = WorkflowState(
        run_id="run-test123",
        description="Test task",
        approval_status="approved"
    )
    mock_run_store.load_workflow_state.return_value = mock_state
    mock_run_store.save_workflow_state.return_value = True
    
    graph = OrchestratorGraph(mock_run_store)
    
    # Should not raise exception
    result = graph.execute_plan("run-test123")
    
    # Verify it was called
    mock_run_store.load_workflow_state.assert_called_once()


@pytest.mark.unit
def test_plan_node():
    """Test plan_node function."""
    state = WorkflowState(
        run_id="run-test123",
        description="Test task"
    )
    
    result_state = plan_node(state)
    
    # Should return the state (stub implementation)
    assert result_state.run_id == "run-test123"


@pytest.mark.unit
def test_approval_node():
    """Test approval_node function."""
    state = WorkflowState(
        run_id="run-test123",
        description="Test task"
    )
    
    result_state = approval_node(state)
    
    # Should return the state (stub implementation)
    assert result_state.run_id == "run-test123"


@pytest.mark.unit
def test_execution_node():
    """Test execution_node function."""
    state = WorkflowState(
        run_id="run-test123",
        description="Test task"
    )
    
    result_state = execution_node(state)
    
    # Should return the state (stub implementation)
    assert result_state.run_id == "run-test123"


@pytest.mark.unit
def test_verification_node():
    """Test verification_node function."""
    state = WorkflowState(
        run_id="run-test123",
        description="Test task"
    )
    
    result_state = verification_node(state)
    
    # Should return the state (stub implementation)
    assert result_state.run_id == "run-test123"


@pytest.mark.unit
def test_workflow_state_with_error():
    """Test WorkflowState with error."""
    state = WorkflowState(
        run_id="run-test123",
        description="Test task",
        error="Test error message"
    )
    
    assert state.error == "Test error message"


@pytest.mark.unit
def test_workflow_state_with_metadata():
    """Test WorkflowState with metadata."""
    state = WorkflowState(
        run_id="run-test123",
        description="Test task",
        metadata={"key": "value", "number": 42}
    )
    
    assert state.metadata["key"] == "value"
    assert state.metadata["number"] == 42
