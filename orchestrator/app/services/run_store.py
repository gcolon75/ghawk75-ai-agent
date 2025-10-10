"""
Run store service for Project-Valine Orchestrator.

Provides persistence layer for orchestration runs using DynamoDB.
"""
import logging
import time
import uuid
from typing import Any, Dict, List, Optional
import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class RunStore:
    """
    Service for storing and retrieving orchestration run data.
    
    Uses DynamoDB for persistent storage of run state, plans, and results.
    """
    
    def __init__(self, table_name: str):
        """
        Initialize run store.
        
        Args:
            table_name: DynamoDB table name
        """
        self.table_name = table_name
        self.dynamodb = boto3.resource("dynamodb")
        self.table = self.dynamodb.Table(table_name) if table_name else None
        logger.info(f"Initialized RunStore with table {table_name}")
    
    def generate_run_id(self) -> str:
        """
        Generate unique run identifier.
        
        Returns:
            Unique run ID string
        """
        return f"run-{uuid.uuid4().hex[:12]}"
    
    def create_run(
        self,
        description: str,
        status: str = "planning",
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create a new orchestration run.
        
        Args:
            description: Task description
            status: Initial status (default: planning)
            metadata: Optional metadata dictionary
            
        Returns:
            Generated run ID
        """
        run_id = self.generate_run_id()
        
        item = {
            "run_id": run_id,
            "description": description,
            "status": status,
            "created_at": int(time.time()),
            "updated_at": int(time.time()),
            "metadata": metadata or {}
        }
        
        if self.table:
            try:
                self.table.put_item(Item=item)
                logger.info(f"Created run {run_id}")
            except ClientError as e:
                logger.error(f"Failed to create run: {str(e)}")
                raise
        
        return run_id
    
    def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a run by ID.
        
        Args:
            run_id: Run identifier
            
        Returns:
            Run data dictionary or None if not found
        """
        if not self.table:
            logger.error("DynamoDB table not initialized")
            return None
        
        try:
            response = self.table.get_item(Key={"run_id": run_id})
            return response.get("Item")
        except ClientError as e:
            logger.error(f"Failed to get run {run_id}: {str(e)}")
            return None
    
    def update_run(
        self,
        run_id: str,
        status: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> bool:
        """
        Update run attributes.
        
        Args:
            run_id: Run identifier
            status: Optional new status
            metadata: Optional metadata to merge
            **kwargs: Additional attributes to update
            
        Returns:
            True on success, False on failure
        """
        if not self.table:
            logger.error("DynamoDB table not initialized")
            return False
        
        # Build update expression
        update_parts = ["updated_at = :updated_at"]
        attr_values = {":updated_at": int(time.time())}
        attr_names = {}
        
        if status:
            update_parts.append("#status = :status")
            attr_values[":status"] = status
            attr_names["#status"] = "status"
        
        if metadata:
            update_parts.append("metadata = :metadata")
            attr_values[":metadata"] = metadata
        
        for key, value in kwargs.items():
            # Use attribute name placeholder for reserved keywords
            placeholder = f"#{key}"
            update_parts.append(f"{placeholder} = :{key}")
            attr_values[f":{key}"] = value
            attr_names[placeholder] = key
        
        update_expr = "SET " + ", ".join(update_parts)
        
        try:
            update_params = {
                "Key": {"run_id": run_id},
                "UpdateExpression": update_expr,
                "ExpressionAttributeValues": attr_values
            }
            if attr_names:
                update_params["ExpressionAttributeNames"] = attr_names
            
            self.table.update_item(**update_params)
            logger.info(f"Updated run {run_id}")
            return True
        except ClientError as e:
            logger.error(f"Failed to update run {run_id}: {str(e)}")
            return False
    
    def list_active_runs(self) -> List[Dict[str, Any]]:
        """
        List all active (non-completed) runs.
        
        Returns:
            List of run data dictionaries
        """
        if not self.table:
            logger.error("DynamoDB table not initialized")
            return []
        
        try:
            response = self.table.scan(
                FilterExpression="attribute_exists(#status) AND #status <> :completed AND #status <> :failed",
                ExpressionAttributeNames={"#status": "status"},
                ExpressionAttributeValues={
                    ":completed": "completed",
                    ":failed": "failed"
                }
            )
            return response.get("Items", [])
        except ClientError as e:
            logger.error(f"Failed to list active runs: {str(e)}")
            return []
    
    def delete_run(self, run_id: str) -> bool:
        """
        Delete a run.
        
        Args:
            run_id: Run identifier
            
        Returns:
            True on success, False on failure
        """
        if not self.table:
            logger.error("DynamoDB table not initialized")
            return False
        
        try:
            self.table.delete_item(Key={"run_id": run_id})
            logger.info(f"Deleted run {run_id}")
            return True
        except ClientError as e:
            logger.error(f"Failed to delete run {run_id}: {str(e)}")
            return False
    
    def save_workflow_state(self, run_id: str, state: Any) -> bool:
        """
        Save workflow state for a run.
        
        Args:
            run_id: Run identifier
            state: WorkflowState object
            
        Returns:
            True on success, False on failure
        """
        # Convert state to dict for storage
        state_dict = {
            "run_id": state.run_id,
            "description": state.description,
            "plan": state.plan,
            "approval_status": state.approval_status,
            "execution_result": state.execution_result,
            "error": state.error,
            "metadata": state.metadata
        }
        
        return self.update_run(run_id, workflow_state=state_dict)
    
    def load_workflow_state(self, run_id: str) -> Optional[Any]:
        """
        Load workflow state for a run.
        
        Args:
            run_id: Run identifier
            
        Returns:
            WorkflowState object or None if not found
        """
        run = self.get_run(run_id)
        if not run:
            return None
        
        # Import here to avoid circular dependency
        from orchestrator.graph import WorkflowState
        
        workflow_state_dict = run.get("workflow_state")
        if workflow_state_dict:
            return WorkflowState(
                run_id=workflow_state_dict.get("run_id", run_id),
                description=workflow_state_dict.get("description", ""),
                plan=workflow_state_dict.get("plan"),
                approval_status=workflow_state_dict.get("approval_status", "pending"),
                execution_result=workflow_state_dict.get("execution_result"),
                error=workflow_state_dict.get("error"),
                metadata=workflow_state_dict.get("metadata", {})
            )
        
        # If no workflow_state stored yet, create from run data
        return WorkflowState(
            run_id=run_id,
            description=run.get("description", ""),
            approval_status=run.get("status", "pending"),
            metadata=run.get("metadata", {})
        )
