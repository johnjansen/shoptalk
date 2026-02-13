"""Conversation model for managing chat sessions."""
from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID, uuid4

from .message import Message


class Conversation(BaseModel):
    """A complete conversation session."""
    id: UUID = Field(default_factory=uuid4, description="Unique session identifier")
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="When conversation started"
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Last modification time"
    )
    messages: list[Message] = Field(
        default_factory=list,
        description="Ordered message history"
    )
    metadata: dict[str, str] = Field(
        default_factory=dict,
        description="Optional metadata (title, tags, etc.)"
    )

    model_config = {"frozen": False}  # Allow adding messages

    def add_message(self, message: Message) -> None:
        """Add a message to the conversation and update timestamp."""
        self.messages.append(message)
        self.updated_at = datetime.now(timezone.utc)

    def get_context_messages(self, limit: Optional[int] = None) -> list[Message]:
        """Get recent messages for LLM context, optionally limited."""
        if limit:
            return self.messages[-limit:]
        return self.messages

    def message_count(self) -> int:
        """Total number of messages in conversation."""
        return len(self.messages)
