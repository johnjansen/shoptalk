"""Message model for conversation tracking."""
from enum import Enum
from datetime import datetime, timezone
from typing import Optional, Any
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class MessageRole(str, Enum):
    """Role of message sender."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ToolCall(BaseModel):
    """Represents a tool invocation by the agent."""
    tool_name: str = Field(description="Name of the tool that was called")
    parameters: dict[str, Any] = Field(description="Parameters passed to the tool")
    result: Optional[str] = Field(default=None, description="Tool execution result")
    success: bool = Field(default=True, description="Whether tool execution succeeded")
    error: Optional[str] = Field(default=None, description="Error message if tool failed")


class Message(BaseModel):
    """A single message in the conversation."""
    id: UUID = Field(default_factory=uuid4, description="Unique message identifier")
    role: MessageRole = Field(description="Who sent this message")
    content: str = Field(description="Message text content")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="When message was created"
    )
    tool_calls: list[ToolCall] = Field(
        default_factory=list,
        description="Tools called during this message"
    )

    model_config = {"frozen": False}  # Allow mutation for adding tool results
