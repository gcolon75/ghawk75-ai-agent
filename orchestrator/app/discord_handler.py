"""
Discord slash command handler for Project-Valine Orchestrator.

Processes Discord interactions for /plan, /approve, /status, and /ship commands.
"""
import json
import os
import logging
from typing import Any, Dict

from services.discord import DiscordService
from services.run_store import RunStore
from orchestrator.graph import OrchestratorGraph

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize services
discord_service = DiscordService(os.environ.get("DISCORD_BOT_TOKEN", ""))
run_store = RunStore(os.environ.get("RUN_STORE_TABLE", "project-valine-runs"))
orchestrator = OrchestratorGraph(run_store)

DISCORD_PUBLIC_KEY = os.environ.get("DISCORD_PUBLIC_KEY", "")


def verify_discord_signature(event: Dict[str, Any]) -> bool:
    """
    Verify Discord interaction signature using Ed25519.
    
    Args:
        event: API Gateway event
        
    Returns:
        True if signature is valid or no public key configured
    """
    if not DISCORD_PUBLIC_KEY:
        logger.warning("No Discord public key configured - skipping signature verification")
        return True
    
    try:
        from nacl.signing import VerifyKey
        from nacl.exceptions import BadSignatureError
        
        headers = event.get("headers", {})
        signature = headers.get("x-signature-ed25519", "")
        timestamp = headers.get("x-signature-timestamp", "")
        body = event.get("body", "")
        
        if not signature or not timestamp:
            logger.error("Missing Discord signature headers")
            return False
        
        verify_key = VerifyKey(bytes.fromhex(DISCORD_PUBLIC_KEY))
        message = timestamp + body
        
        verify_key.verify(message.encode(), bytes.fromhex(signature))
        return True
        
    except BadSignatureError:
        logger.error("Invalid Discord signature")
        return False
    except ImportError:
        logger.warning("PyNaCl not installed - skipping signature verification")
        return True
    except Exception as e:
        logger.error(f"Error verifying Discord signature: {str(e)}")
        return False


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler for Discord webhook interactions.
    
    Args:
        event: API Gateway event containing Discord interaction
        context: Lambda context object
        
    Returns:
        API Gateway response with interaction result
    """
    try:
        logger.info(f"Received Discord interaction: {json.dumps(event)}")
        
        # Verify Discord signature if public key is configured
        if DISCORD_PUBLIC_KEY:
            if not verify_discord_signature(event):
                logger.warning("Invalid Discord signature")
                return {
                    "statusCode": 401,
                    "body": json.dumps({"error": "Invalid signature"})
                }
        
        # Parse Discord interaction from body
        body = json.loads(event.get("body", "{}"))
        interaction_type = body.get("type")
        
        # Handle Discord ping verification
        if interaction_type == 1:
            return {
                "statusCode": 200,
                "body": json.dumps({"type": 1})
            }
        
        # Handle application command
        if interaction_type == 2:
            data = body.get("data", {})
            command_name = data.get("name")
            options = {opt["name"]: opt["value"] for opt in data.get("options", [])}
            
            # Route to appropriate command handler
            if command_name == "plan":
                response = handle_plan_command(options)
            elif command_name == "approve":
                response = handle_approve_command(options)
            elif command_name == "status":
                response = handle_status_command(options)
            elif command_name == "ship":
                response = handle_ship_command(options)
            else:
                response = {
                    "type": 4,
                    "data": {
                        "content": f"Unknown command: {command_name}"
                    }
                }
            
            return {
                "statusCode": 200,
                "body": json.dumps(response)
            }
        
        # Unknown interaction type
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Unknown interaction type"})
        }
        
    except Exception as e:
        logger.error(f"Error handling Discord interaction: {str(e)}", exc_info=True)
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Internal server error"})
        }


def handle_plan_command(options: Dict[str, Any]) -> Dict[str, Any]:
    """Handle /plan command - create new orchestration plan."""
    description = options.get("description", "")
    
    if not description:
        return {
            "type": 4,
            "data": {
                "content": "❌ Please provide a task description."
            }
        }
    
    # Create new run in store
    run_id = run_store.create_run(description=description, status="planning")
    
    # TODO: Integrate with orchestrator graph for actual planning
    # For now, return stub response
    return {
        "type": 4,
        "data": {
            "content": f"✅ Created plan `{run_id}`\n\n📋 Description: {description}\n\n"
                      f"Use `/approve {run_id}` to execute this plan."
        }
    }


def handle_approve_command(options: Dict[str, Any]) -> Dict[str, Any]:
    """Handle /approve command - approve and execute a plan."""
    run_id = options.get("run_id", "")
    
    if not run_id:
        return {
            "type": 4,
            "data": {
                "content": "❌ Please provide a run ID to approve."
            }
        }
    
    # Retrieve run from store
    run = run_store.get_run(run_id)
    if not run:
        return {
            "type": 4,
            "data": {
                "content": f"❌ Run `{run_id}` not found."
            }
        }
    
    # Update run status to approved
    run_store.update_run(run_id, status="approved")
    
    # TODO: Trigger orchestrator execution
    return {
        "type": 4,
        "data": {
            "content": f"✅ Approved run `{run_id}`\n\n⚙️ Execution started..."
        }
    }


def handle_status_command(options: Dict[str, Any]) -> Dict[str, Any]:
    """Handle /status command - check run status."""
    run_id = options.get("run_id")
    
    if run_id:
        # Get specific run status
        run = run_store.get_run(run_id)
        if not run:
            return {
                "type": 4,
                "data": {
                    "content": f"❌ Run `{run_id}` not found."
                }
            }
        
        return {
            "type": 4,
            "data": {
                "content": f"📊 Status for `{run_id}`:\n\n"
                          f"Status: {run.get('status', 'unknown')}\n"
                          f"Description: {run.get('description', 'N/A')}\n"
                          f"Created: {run.get('created_at', 'N/A')}"
            }
        }
    else:
        # List all active runs
        active_runs = run_store.list_active_runs()
        if not active_runs:
            return {
                "type": 4,
                "data": {
                    "content": "📊 No active runs found."
                }
            }
        
        run_list = "\n".join([
            f"• `{run['run_id']}` - {run.get('status', 'unknown')}"
            for run in active_runs
        ])
        
        return {
            "type": 4,
            "data": {
                "content": f"📊 Active runs:\n\n{run_list}"
            }
        }


def handle_ship_command(options: Dict[str, Any]) -> Dict[str, Any]:
    """Handle /ship command - deploy/ship completed work."""
    run_id = options.get("run_id", "")
    
    if not run_id:
        return {
            "type": 4,
            "data": {
                "content": "❌ Please provide a run ID to ship."
            }
        }
    
    # Retrieve run from store
    run = run_store.get_run(run_id)
    if not run:
        return {
            "type": 4,
            "data": {
                "content": f"❌ Run `{run_id}` not found."
            }
        }
    
    # Update run status
    run_store.update_run(run_id, status="shipped")
    
    # TODO: Implement actual shipping logic
    return {
        "type": 4,
        "data": {
            "content": f"🚢 Shipped run `{run_id}`!"
        }
    }
