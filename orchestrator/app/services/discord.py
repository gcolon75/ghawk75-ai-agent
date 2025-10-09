"""
Discord service for Project-Valine Orchestrator.

Provides high-level abstractions for Discord operations.
"""
import logging
from typing import Any, Dict, List, Optional
import discord
from discord import Webhook
import aiohttp

logger = logging.getLogger(__name__)


class DiscordService:
    """
    Service for interacting with Discord API.
    
    Handles sending messages, embeds, and managing interactions.
    """
    
    def __init__(self, token: str):
        """
        Initialize Discord service.
        
        Args:
            token: Discord bot token
        """
        self.token = token
        self.bot = None
        logger.info("Initialized DiscordService")
    
    async def send_message(
        self,
        channel_id: int,
        content: str,
        embed: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Send a message to a Discord channel.
        
        Args:
            channel_id: Discord channel ID
            content: Message content
            embed: Optional embed data
            
        Returns:
            True on success, False on failure
        """
        if not self.token:
            logger.error("Discord token not configured")
            return False
        
        try:
            # Use webhook or bot client to send message
            # For Lambda, we'll use webhooks
            logger.info(f"Sending message to channel {channel_id}")
            # TODO: Implement actual message sending
            return True
            
        except Exception as e:
            logger.error(f"Failed to send Discord message: {str(e)}")
            return False
    
    def create_embed(
        self,
        title: str,
        description: str,
        color: int = 0x00FF00,
        fields: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Create a Discord embed.
        
        Args:
            title: Embed title
            description: Embed description
            color: Embed color (hex)
            fields: Optional list of field dicts with 'name' and 'value'
            
        Returns:
            Embed data dictionary
        """
        embed = {
            "title": title,
            "description": description,
            "color": color,
            "fields": fields or []
        }
        
        return embed
    
    def create_status_embed(
        self,
        run_id: str,
        status: str,
        description: str,
        additional_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create an embed for run status updates.
        
        Args:
            run_id: Run identifier
            status: Current status
            description: Task description
            additional_info: Optional additional fields
            
        Returns:
            Embed data dictionary
        """
        # Choose color based on status
        status_colors = {
            "planning": 0x3498DB,  # Blue
            "pending": 0xF39C12,   # Orange
            "approved": 0x2ECC71,  # Green
            "executing": 0x9B59B6, # Purple
            "completed": 0x27AE60, # Dark green
            "failed": 0xE74C3C,    # Red
            "canceled": 0x95A5A6   # Gray
        }
        
        color = status_colors.get(status.lower(), 0x95A5A6)
        
        fields = [
            {"name": "Run ID", "value": f"`{run_id}`", "inline": True},
            {"name": "Status", "value": status.title(), "inline": True}
        ]
        
        if additional_info:
            for key, value in additional_info.items():
                fields.append({
                    "name": key.replace("_", " ").title(),
                    "value": str(value),
                    "inline": True
                })
        
        return self.create_embed(
            title="Orchestrator Run Status",
            description=description,
            color=color,
            fields=fields
        )
    
    async def send_status_update(
        self,
        channel_id: int,
        run_id: str,
        status: str,
        description: str,
        additional_info: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Send a status update embed to Discord.
        
        Args:
            channel_id: Discord channel ID
            run_id: Run identifier
            status: Current status
            description: Task description
            additional_info: Optional additional fields
            
        Returns:
            True on success, False on failure
        """
        embed = self.create_status_embed(
            run_id=run_id,
            status=status,
            description=description,
            additional_info=additional_info
        )
        
        return await self.send_message(
            channel_id=channel_id,
            content="",
            embed=embed
        )
    
    async def send_error_message(
        self,
        channel_id: int,
        error_message: str,
        run_id: Optional[str] = None
    ) -> bool:
        """
        Send an error message to Discord.
        
        Args:
            channel_id: Discord channel ID
            error_message: Error description
            run_id: Optional run identifier
            
        Returns:
            True on success, False on failure
        """
        embed = {
            "title": "❌ Orchestrator Error",
            "description": error_message,
            "color": 0xE74C3C,  # Red
            "fields": []
        }
        
        if run_id:
            embed["fields"].append({
                "name": "Run ID",
                "value": f"`{run_id}`",
                "inline": True
            })
        
        return await self.send_message(
            channel_id=channel_id,
            content="",
            embed=embed
        )
    
    def format_interaction_response(
        self,
        content: str,
        ephemeral: bool = False,
        embed: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Format a Discord interaction response.
        
        Args:
            content: Response content
            ephemeral: Whether message is only visible to user
            embed: Optional embed data
            
        Returns:
            Interaction response dictionary
        """
        response = {
            "type": 4,  # CHANNEL_MESSAGE_WITH_SOURCE
            "data": {
                "content": content,
                "flags": 64 if ephemeral else 0
            }
        }
        
        if embed:
            response["data"]["embeds"] = [embed]
        
        return response
