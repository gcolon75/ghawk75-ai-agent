"""Tests for GitHub webhook handler."""
import json
import pytest
from unittest.mock import Mock, patch
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../app'))

import github_webhook


@pytest.mark.unit
def test_verify_signature_valid():
    """Test signature verification with valid signature."""
    import hmac
    import hashlib
    
    secret = "test_secret"
    body = '{"test": "body"}'
    
    # Calculate expected signature
    expected_sig = "sha256=" + hmac.new(
        secret.encode(),
        body.encode(),
        hashlib.sha256
    ).hexdigest()
    
    with patch.dict(os.environ, {"GITHUB_WEBHOOK_SECRET": secret}):
        # Re-import to get updated WEBHOOK_SECRET
        import importlib
        importlib.reload(github_webhook)
        
        event = {
            "body": body,
            "headers": {
                "x-hub-signature-256": expected_sig
            }
        }
        
        result = github_webhook.verify_signature(event)
        assert result is True


@pytest.mark.unit
def test_verify_signature_missing_header():
    """Test signature verification with missing header."""
    with patch.dict(os.environ, {"GITHUB_WEBHOOK_SECRET": "secret"}):
        event = {
            "body": "test body",
            "headers": {}
        }
        
        result = github_webhook.verify_signature(event)
        assert result is False


@pytest.mark.unit
def test_lambda_handler_no_secret_configured():
    """Test webhook when no secret is configured."""
    with patch.dict(os.environ, {"GITHUB_WEBHOOK_SECRET": ""}):
        # Re-import to get updated WEBHOOK_SECRET
        import importlib
        importlib.reload(github_webhook)
        
        event = {
            "body": json.dumps({"action": "opened", "pull_request": {"number": 1}, "repository": {"full_name": "test/repo"}}),
            "headers": {
                "x-github-event": "pull_request",
                "x-hub-signature-256": "invalid"
            }
        }
        
        response = github_webhook.lambda_handler(event, None)
        
        # Should succeed when no secret is configured (warning mode)
        assert response["statusCode"] == 200


@pytest.mark.unit
def test_lambda_handler_pull_request_event():
    """Test handling pull request event."""
    with patch('github_webhook.verify_signature', return_value=True):
        with patch('github_webhook.handle_pull_request') as mock_handler:
            event = {
                "body": json.dumps({
                    "action": "opened",
                    "pull_request": {"number": 1, "title": "Test PR"},
                    "repository": {"full_name": "test/repo"}
                }),
                "headers": {
                    "x-github-event": "pull_request",
                    "x-hub-signature-256": "valid"
                }
            }
            
            response = github_webhook.lambda_handler(event, None)
            
            assert response["statusCode"] == 200
            mock_handler.assert_called_once()


@pytest.mark.unit
def test_lambda_handler_issue_comment_event():
    """Test handling issue comment event."""
    with patch('github_webhook.verify_signature', return_value=True):
        with patch('github_webhook.handle_issue_comment') as mock_handler:
            event = {
                "body": json.dumps({
                    "action": "created",
                    "issue": {"number": 1},
                    "comment": {"body": "test comment"}
                }),
                "headers": {
                    "x-github-event": "issue_comment",
                    "x-hub-signature-256": "valid"
                }
            }
            
            response = github_webhook.lambda_handler(event, None)
            
            assert response["statusCode"] == 200
            mock_handler.assert_called_once()


@pytest.mark.unit
def test_lambda_handler_push_event():
    """Test handling push event."""
    with patch('github_webhook.verify_signature', return_value=True):
        with patch('github_webhook.handle_push') as mock_handler:
            event = {
                "body": json.dumps({
                    "ref": "refs/heads/main",
                    "commits": [{"id": "abc123"}],
                    "repository": {"full_name": "test/repo"}
                }),
                "headers": {
                    "x-github-event": "push",
                    "x-hub-signature-256": "valid"
                }
            }
            
            response = github_webhook.lambda_handler(event, None)
            
            assert response["statusCode"] == 200
            mock_handler.assert_called_once()


@pytest.mark.unit
def test_lambda_handler_unsupported_event():
    """Test handling unsupported event type."""
    with patch('github_webhook.verify_signature', return_value=True):
        event = {
            "body": json.dumps({"action": "test"}),
            "headers": {
                "x-github-event": "unsupported",
                "x-hub-signature-256": "valid"
            }
        }
        
        response = github_webhook.lambda_handler(event, None)
        
        assert response["statusCode"] == 200


@pytest.mark.unit
def test_handle_pull_request_opened():
    """Test handling opened PR."""
    payload = {
        "action": "opened",
        "pull_request": {
            "number": 1,
            "title": "Orchestrator: Test PR",
            "body": "[orchestrator] test"
        },
        "repository": {"full_name": "test/repo"}
    }
    
    # Should not raise exception
    github_webhook.handle_pull_request(payload)


@pytest.mark.unit
def test_handle_pull_request_closed_merged():
    """Test handling merged PR."""
    payload = {
        "action": "closed",
        "pull_request": {
            "number": 1,
            "merged": True
        },
        "repository": {"full_name": "test/repo"}
    }
    
    # Should not raise exception
    github_webhook.handle_pull_request(payload)
