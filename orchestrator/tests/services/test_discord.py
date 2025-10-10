"""Tests for discord service."""
import pytest
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../app'))

from services.discord import DiscordService


@pytest.mark.unit
def test_discord_service_init():
    """Test DiscordService initialization."""
    service = DiscordService("test_token")
    assert service.token == "test_token"
    assert service.bot is None


@pytest.mark.unit
def test_create_embed():
    """Test creating a Discord embed."""
    service = DiscordService("test_token")
    
    embed = service.create_embed(
        title="Test Title",
        description="Test Description",
        color=0xFF0000,
        fields=[{"name": "Field1", "value": "Value1"}]
    )
    
    assert embed["title"] == "Test Title"
    assert embed["description"] == "Test Description"
    assert embed["color"] == 0xFF0000
    assert len(embed["fields"]) == 1
    assert embed["fields"][0]["name"] == "Field1"


@pytest.mark.unit
def test_create_status_embed():
    """Test creating a status embed."""
    service = DiscordService("test_token")
    
    embed = service.create_status_embed(
        run_id="run-test123",
        status="planning",
        description="Test task",
        additional_info={"duration": "5s"}
    )
    
    assert embed["title"] == "Orchestrator Run Status"
    assert embed["description"] == "Test task"
    assert embed["color"] == 0x3498DB  # Blue for planning
    
    # Check fields
    fields = {f["name"]: f["value"] for f in embed["fields"]}
    assert "Run ID" in fields
    assert "Status" in fields
    assert "Duration" in fields


@pytest.mark.unit
def test_create_status_embed_colors():
    """Test different status colors."""
    service = DiscordService("test_token")
    
    status_colors = {
        "planning": 0x3498DB,
        "approved": 0x2ECC71,
        "executing": 0x9B59B6,
        "completed": 0x27AE60,
        "failed": 0xE74C3C,
        "unknown": 0x95A5A6
    }
    
    for status, expected_color in status_colors.items():
        embed = service.create_status_embed("run-test", status, "Test")
        assert embed["color"] == expected_color


@pytest.mark.unit
def test_format_interaction_response():
    """Test formatting a Discord interaction response."""
    service = DiscordService("test_token")
    
    # Non-ephemeral response
    response = service.format_interaction_response(
        content="Test message",
        ephemeral=False
    )
    
    assert response["type"] == 4
    assert response["data"]["content"] == "Test message"
    assert response["data"]["flags"] == 0
    
    # Ephemeral response
    ephemeral_response = service.format_interaction_response(
        content="Secret message",
        ephemeral=True
    )
    
    assert ephemeral_response["data"]["flags"] == 64


@pytest.mark.unit
def test_format_interaction_response_with_embed():
    """Test formatting response with embed."""
    service = DiscordService("test_token")
    
    embed = {"title": "Test", "description": "Test embed"}
    response = service.format_interaction_response(
        content="Test",
        embed=embed
    )
    
    assert "embeds" in response["data"]
    assert response["data"]["embeds"][0] == embed


@pytest.mark.unit
@pytest.mark.asyncio
async def test_send_message_no_token():
    """Test sending message without token."""
    service = DiscordService("")
    
    result = await service.send_message(
        channel_id=123,
        content="Test"
    )
    
    assert result is False
