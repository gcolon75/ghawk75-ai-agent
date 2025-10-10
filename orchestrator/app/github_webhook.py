"""
GitHub webhook handler for Project-Valine Orchestrator.

Processes GitHub webhook events such as PR creation, comments, and status changes.
"""

import hashlib
import hmac
import json
import logging
import os
from typing import Any

from orchestrator.graph import OrchestratorGraph
from services.github import GitHubService
from services.run_store import RunStore

logger = logging.getLogger()
log_level = os.environ.get("LOG_LEVEL", "INFO")
logger.setLevel(getattr(logging, log_level, logging.INFO))

# Initialize services
github_service = GitHubService(os.environ.get("GITHUB_TOKEN", ""))
# TODO: Remove RUN_STORE_TABLE fallback after migration
run_store = RunStore(
    os.environ.get("RUN_TABLE_NAME")
    or os.environ.get("RUN_STORE_TABLE", "project-valine-runs")
)
orchestrator = OrchestratorGraph(run_store)

WEBHOOK_SECRET = os.environ.get("GITHUB_WEBHOOK_SECRET", "")


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """
    AWS Lambda handler for GitHub webhook events.

    Args:
        event: API Gateway event containing GitHub webhook payload
        context: Lambda context object

    Returns:
        API Gateway response
    """
    try:
        logger.info(f"Received GitHub webhook: {json.dumps(event)}")

        # Verify webhook signature if secret is configured
        if WEBHOOK_SECRET:
            if not verify_signature(event):
                logger.warning("Invalid webhook signature")
                return {
                    "statusCode": 401,
                    "body": json.dumps({"error": "Invalid signature"}),
                }

        # Parse webhook payload
        body = json.loads(event.get("body", "{}"))
        headers = event.get("headers", {})
        event_type = headers.get("X-GitHub-Event", headers.get("x-github-event", ""))

        # Route to appropriate handler based on event type
        if event_type == "pull_request":
            handle_pull_request(body)
        elif event_type == "issue_comment":
            handle_issue_comment(body)
        elif event_type == "push":
            handle_push(body)
        elif event_type == "ping":
            logger.info("Received GitHub webhook ping")
        else:
            logger.info(f"Unhandled event type: {event_type}")

        return {"statusCode": 200, "body": json.dumps({"status": "ok"})}

    except Exception as e:
        logger.error(f"Error handling GitHub webhook: {str(e)}", exc_info=True)
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Internal server error"}),
        }


def verify_signature(event: dict[str, Any]) -> bool:
    """
    Verify GitHub webhook signature.

    Args:
        event: API Gateway event

    Returns:
        True if signature is valid, False otherwise
    """
    headers = event.get("headers", {})
    signature = headers.get(
        "X-Hub-Signature-256", headers.get("x-hub-signature-256", "")
    )

    if not signature:
        return False

    body = event.get("body", "")
    expected_signature = (
        "sha256="
        + hmac.new(WEBHOOK_SECRET.encode(), body.encode(), hashlib.sha256).hexdigest()
    )

    return hmac.compare_digest(signature, expected_signature)


def handle_pull_request(payload: dict[str, Any]) -> None:
    """
    Handle pull request events.

    Args:
        payload: GitHub webhook payload
    """
    action = payload.get("action")
    pr = payload.get("pull_request", {})
    pr_number = pr.get("number")
    pr_title = pr.get("title", "")
    pr_body = pr.get("body", "")
    repo_full_name = payload.get("repository", {}).get("full_name", "")

    logger.info(f"PR #{pr_number} {action} in {repo_full_name}")

    if action == "opened":
        # New PR created - check if it's from orchestrator
        if "Orchestrator:" in pr_title or "[orchestrator]" in pr_body.lower():
            logger.info(f"Detected orchestrator PR #{pr_number}")
            # TODO: Link PR to run and update status

    elif action == "closed":
        merged = pr.get("merged", False)
        if merged:
            logger.info(f"PR #{pr_number} merged")
            # TODO: Update run status to completed


def handle_issue_comment(payload: dict[str, Any]) -> None:
    """
    Handle issue comment events.

    Args:
        payload: GitHub webhook payload
    """
    action = payload.get("action")
    comment = payload.get("comment", {})
    comment_body = comment.get("body", "")
    issue = payload.get("issue", {})
    issue_number = issue.get("number")
    is_pr = "pull_request" in issue

    logger.info(f"Comment {action} on {'PR' if is_pr else 'issue'} #{issue_number}")

    if action == "created" and is_pr:
        # Check for orchestrator commands in PR comments
        if comment_body.strip().startswith("/orchestrator"):
            logger.info(f"Orchestrator command in PR #{issue_number}")
            # TODO: Parse and execute orchestrator commands from comments


def handle_push(payload: dict[str, Any]) -> None:
    """
    Handle push events.

    Args:
        payload: GitHub webhook payload
    """
    ref = payload.get("ref", "")
    repo_full_name = payload.get("repository", {}).get("full_name", "")
    commits = payload.get("commits", [])

    logger.info(f"Push to {ref} in {repo_full_name} ({len(commits)} commits)")

    # TODO: Check if push is related to an orchestrator run
    # and update run status accordingly
