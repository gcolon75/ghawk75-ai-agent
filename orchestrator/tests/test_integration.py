"""Integration tests for orchestrator configuration."""

import os
import pytest
import yaml


@pytest.mark.integration
def test_template_has_correct_environment_variables():
    """Test that SAM template uses correct environment variable names."""
    template_path = os.path.join(
        os.path.dirname(__file__), "..", "template.yaml"
    )
    
    with open(template_path, "r") as f:
        # Use BaseLoader to avoid issues with CloudFormation intrinsic functions
        template = yaml.load(f, Loader=yaml.BaseLoader)
    
    # Check that RUN_TABLE_NAME is used, not RUN_STORE_TABLE
    env_vars = template["Globals"]["Function"]["Environment"]["Variables"]
    assert "RUN_TABLE_NAME" in env_vars, "Template should use RUN_TABLE_NAME"
    assert "RUN_STORE_TABLE" not in env_vars, "Template should not use RUN_STORE_TABLE"


@pytest.mark.integration
def test_template_has_correct_api_paths():
    """Test that SAM template defines correct API paths."""
    template_path = os.path.join(
        os.path.dirname(__file__), "..", "template.yaml"
    )
    
    with open(template_path, "r") as f:
        template = yaml.load(f, Loader=yaml.BaseLoader)
    
    # Check GitHub webhook path
    github_path = template["Resources"]["GitHubWebhookFunction"]["Properties"]["Events"]["GitHubWebhook"]["Properties"]["Path"]
    assert github_path == "/github/webhook", f"GitHub webhook path should be /github/webhook, got {github_path}"
    
    # Check Discord path
    discord_path = template["Resources"]["DiscordHandlerFunction"]["Properties"]["Events"]["DiscordWebhook"]["Properties"]["Path"]
    assert discord_path == "/discord", f"Discord path should be /discord, got {discord_path}"


@pytest.mark.integration
def test_template_uses_dynamic_table_naming():
    """Test that SAM template uses dynamic table naming with Stage parameter."""
    template_path = os.path.join(
        os.path.dirname(__file__), "..", "template.yaml"
    )
    
    with open(template_path, "r") as f:
        template = yaml.load(f, Loader=yaml.BaseLoader)
    
    # Check table name uses !Sub with Stage parameter
    table_name = template["Resources"]["RunStoreTable"]["Properties"]["TableName"]
    assert "valine-orchestrator-runs-" in table_name, "Table name should include valine-orchestrator-runs- prefix"
    assert "${Stage}" in table_name or "Stage" in table_name, "Table name should use Stage parameter"


@pytest.mark.integration
def test_template_output_urls_are_correct():
    """Test that SAM template outputs have correct URL paths."""
    template_path = os.path.join(
        os.path.dirname(__file__), "..", "template.yaml"
    )
    
    with open(template_path, "r") as f:
        template = yaml.load(f, Loader=yaml.BaseLoader)
    
    # Check GitHub webhook output URL
    github_url = template["Outputs"]["GitHubWebhookUrl"]["Value"]
    assert "/github/webhook" in github_url, f"GitHub webhook output should include /github/webhook path"
    
    # Check Discord webhook output URL
    discord_url = template["Outputs"]["DiscordWebhookUrl"]["Value"]
    assert "/discord" in discord_url, f"Discord webhook output should include /discord path"


@pytest.mark.unit
def test_handlers_use_correct_env_var():
    """Test that handler modules read from RUN_TABLE_NAME environment variable."""
    import sys
    
    # Add app directory to path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../app"))
    
    # Test with environment variable set
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("RUN_TABLE_NAME", "test-table-name")
        mp.setenv("GITHUB_TOKEN", "test-token")
        mp.setenv("DISCORD_BOT_TOKEN", "test-token")
        
        # Import handlers to check they use the correct env var
        # Note: This will initialize services, so we need to mock AWS
        from unittest.mock import patch, MagicMock
        
        with patch("boto3.resource") as mock_boto:
            mock_dynamodb = MagicMock()
            mock_boto.return_value = mock_dynamodb
            
            # Import github_webhook handler
            import importlib
            if "github_webhook" in sys.modules:
                importlib.reload(sys.modules["github_webhook"])
            else:
                import github_webhook
            
            # Verify that run_store was initialized with the table from RUN_TABLE_NAME
            assert github_webhook.run_store.table_name == "test-table-name"
