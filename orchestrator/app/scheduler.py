"""
Scheduler handler for Project-Valine Orchestrator.

Runs periodic tasks such as status checks, cleanup, and monitoring.
"""
import json
import os
import logging
from datetime import datetime, timedelta
from typing import Any, Dict

from services.run_store import RunStore
from services.discord import DiscordService
from orchestrator.graph import OrchestratorGraph

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize services
run_store = RunStore(os.environ.get("RUN_STORE_TABLE", "project-valine-runs"))
discord_service = DiscordService(os.environ.get("DISCORD_BOT_TOKEN", ""))
orchestrator = OrchestratorGraph(run_store)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler for scheduled tasks.
    
    Runs every 5 minutes to perform maintenance tasks.
    
    Args:
        event: CloudWatch Events event
        context: Lambda context object
        
    Returns:
        Execution result
    """
    try:
        logger.info("Starting scheduled orchestrator tasks")
        
        # Task 1: Check for stale runs
        check_stale_runs()
        
        # Task 2: Update run statuses
        update_run_statuses()
        
        # Task 3: Clean up old completed runs
        cleanup_old_runs()
        
        logger.info("Completed scheduled orchestrator tasks")
        
        return {
            "statusCode": 200,
            "body": json.dumps({
                "status": "success",
                "timestamp": datetime.utcnow().isoformat()
            })
        }
        
    except Exception as e:
        logger.error(f"Error in scheduler: {str(e)}", exc_info=True)
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }


def check_stale_runs() -> None:
    """
    Check for runs that have been in progress too long.
    
    Runs that have been in 'approved' or 'executing' state for more than
    30 minutes are considered stale and should be investigated.
    """
    logger.info("Checking for stale runs")
    
    active_runs = run_store.list_active_runs()
    stale_threshold = datetime.utcnow() - timedelta(minutes=30)
    
    stale_count = 0
    for run in active_runs:
        status = run.get("status", "")
        if status not in ["approved", "executing"]:
            continue
        
        # Check if run has been active too long
        created_at = run.get("created_at", 0)
        created_datetime = datetime.utcfromtimestamp(created_at)
        
        if created_datetime < stale_threshold:
            logger.warning(f"Stale run detected: {run['run_id']} (status: {status})")
            stale_count += 1
            
            # TODO: Send notification to Discord channel
            # TODO: Consider auto-canceling or escalating
    
    if stale_count > 0:
        logger.info(f"Found {stale_count} stale runs")


def update_run_statuses() -> None:
    """
    Update statuses of active runs based on external state.
    
    Checks GitHub PRs, CI status, etc. to keep run state synchronized.
    """
    logger.info("Updating run statuses")
    
    active_runs = run_store.list_active_runs()
    
    for run in active_runs:
        run_id = run.get("run_id")
        status = run.get("status", "")
        
        # Skip runs that don't need status updates
        if status in ["planning", "completed", "failed", "shipped"]:
            continue
        
        logger.debug(f"Checking status for run {run_id}")
        
        # TODO: Query GitHub API for PR status
        # TODO: Update run status based on external state
        # TODO: Post updates to Discord if status changed


def cleanup_old_runs() -> None:
    """
    Archive or delete old completed runs.
    
    Runs that have been completed or failed for more than 7 days
    can be archived to reduce storage costs.
    """
    logger.info("Cleaning up old runs")
    
    # TODO: Implement cleanup logic
    # For now, just log that cleanup would run
    cutoff_date = datetime.utcnow() - timedelta(days=7)
    logger.info(f"Would clean up runs older than {cutoff_date.isoformat()}")
    
    # TODO: Query runs older than cutoff
    # TODO: Archive to S3 or delete
    # TODO: Keep metadata for audit trail
