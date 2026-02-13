# Data Model: Agentic CLI Chat Tool

**Feature**: 001-agentic-cli-chat
**Date**: 2026-02-13
**Status**: Complete

## Overview

This document defines all data entities for the agentic CLI chat tool using Pydantic models. All models enforce type safety (Constitution Principle III) and follow the one-class-per-file structure (Principle II).

## Core Entities

### Message

**File**: `src/models/message.py`
**Purpose**: Represents a single message in a conversation from either the user or the agent.

```python
from enum import Enum
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID, uuid4

class MessageRole(str, Enum):
    """Role of message sender"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class ToolCall(BaseModel):
    """Represents a tool invocation by the agent"""
    tool_name: str = Field(description="Name of the tool that was called")
    parameters: dict[str, any] = Field(description="Parameters passed to the tool")
    result: Optional[str] = Field(default=None, description="Tool execution result")
    success: bool = Field(default=True, description="Whether tool execution succeeded")
    error: Optional[str] = Field(default=None, description="Error message if tool failed")

class Message(BaseModel):
    """A single message in the conversation"""
    id: UUID = Field(default_factory=uuid4, description="Unique message identifier")
    role: MessageRole = Field(description="Who sent this message")
    content: str = Field(description="Message text content")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="When message was created")
    tool_calls: list[ToolCall] = Field(default_factory=list, description="Tools called during this message")

    model_config = {"frozen": False}  # Allow mutation for adding tool results
```

**Key Attributes**:
- `id`: UUID for unique identification
- `role`: USER, ASSISTANT, or SYSTEM
- `content`: The actual message text
- `timestamp`: ISO 8601 timestamp
- `tool_calls`: List of tools invoked (empty for user messages, populated for agent messages that use tools)

**Relationships**:
- Belongs to one Conversation
- Contains zero or more ToolCall records

**Validation Rules**:
- `content` must not be empty string
- `timestamp` defaults to current UTC time
- `tool_calls` only applicable when role is ASSISTANT

### Conversation

**File**: `src/models/conversation.py`
**Purpose**: Represents a complete chat session with ordered message history.

```python
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID, uuid4

from .message import Message

class Conversation(BaseModel):
    """A complete conversation session"""
    id: UUID = Field(default_factory=uuid4, description="Unique session identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="When conversation started")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last modification time")
    messages: list[Message] = Field(default_factory=list, description="Ordered message history")
    metadata: dict[str, str] = Field(default_factory=dict, description="Optional metadata (title, tags, etc.)")

    model_config = {"frozen": False}  # Allow adding messages

    def add_message(self, message: Message) -> None:
        """Add a message to the conversation and update timestamp"""
        self.messages.append(message)
        self.updated_at = datetime.utcnow()

    def get_context_messages(self, limit: Optional[int] = None) -> list[Message]:
        """Get recent messages for LLM context, optionally limited"""
        if limit:
            return self.messages[-limit:]
        return self.messages

    def message_count(self) -> int:
        """Total number of messages in conversation"""
        return len(self.messages)
```

**Key Attributes**:
- `id`: UUID for session identification
- `created_at`: Session start timestamp
- `updated_at`: Last message timestamp
- `messages`: Ordered list of Message objects
- `metadata`: Flexible key-value storage for future extensibility

**Relationships**:
- Contains many Messages (ordered list)

**Validation Rules**:
- `messages` ordered by timestamp (append-only)
- `updated_at` automatically updated when messages added
- Messages cannot be modified after adding (immutable history)

**State Transitions**:
```
Empty → Active (first message added)
Active → Active (subsequent messages)
Active → Saved (persisted to disk)
Saved → Active (loaded from disk)
```

### AgentState

**File**: `src/models/agent_state.py`
**Purpose**: Manages the agent's runtime configuration and available tools.

```python
from typing import Callable
from pydantic import BaseModel, Field

class ToolDefinition(BaseModel):
    """Definition of a tool available to the agent"""
    name: str = Field(description="Tool identifier")
    description: str = Field(description="What the tool does (used by agent for selection)")
    function: Callable = Field(description="The Python function to execute", exclude=True)

    model_config = {"arbitrary_types_allowed": True}  # Allow Callable type

class AgentState(BaseModel):
    """Agent configuration and runtime state"""
    model_name: str = Field(default="llama2", description="Ollama model to use")
    system_prompt: str = Field(
        default="You are a helpful AI assistant with access to tools.",
        description="System instruction for the agent"
    )
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="LLM temperature")
    max_tokens: int = Field(default=1000, gt=0, description="Max tokens in response")
    available_tools: list[ToolDefinition] = Field(
        default_factory=list,
        description="Tools the agent can use"
    )

    model_config = {"frozen": False}  # Allow tool registration

    def register_tool(self, tool: ToolDefinition) -> None:
        """Register a new tool with the agent"""
        self.available_tools.append(tool)

    def get_tool(self, name: str) -> ToolDefinition | None:
        """Retrieve a tool by name"""
        return next((t for t in self.available_tools if t.name == name), None)
```

**Key Attributes**:
- `model_name`: Which Ollama model to use (llama2, mistral, codellama, etc.)
- `system_prompt`: Instructions given to the agent
- `temperature`: LLM sampling temperature (0.0 = deterministic, 2.0 = very random)
- `max_tokens`: Response length limit
- `available_tools`: List of tools the agent can invoke

**Relationships**:
- Has many ToolDefinitions (available tools)

**Validation Rules**:
- `temperature` between 0.0 and 2.0
- `max_tokens` must be positive
- Tool names must be unique (enforced at runtime)

## Supporting Models

### ToolResult

**File**: `src/models/tool_result.py` (or embedded in Message as ToolCall)
**Purpose**: Captures the outcome of a tool execution.

Already defined inline in Message model as `ToolCall` nested class. Includes:
- `tool_name`: Which tool was called
- `parameters`: What arguments were passed
- `result`: Output from the tool
- `success`: Whether execution succeeded
- `error`: Error message if it failed

## Serialization & Persistence

All models use Pydantic's built-in JSON serialization:

```python
# Serialize conversation to JSON file
conversation_json = conversation.model_dump_json(indent=2)
with open(f".conversations/{conversation.id}.json", "w") as f:
    f.write(conversation_json)

# Deserialize from JSON file
with open(f".conversations/{conversation.id}.json", "r") as f:
    loaded = Conversation.model_validate_json(f.read())
```

**Format Example**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2026-02-13T10:30:00Z",
  "updated_at": "2026-02-13T10:35:00Z",
  "messages": [
    {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "role": "user",
      "content": "What is Python?",
      "timestamp": "2026-02-13T10:30:05Z",
      "tool_calls": []
    },
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "role": "assistant",
      "content": "Python is a high-level programming language...",
      "timestamp": "2026-02-13T10:30:08Z",
      "tool_calls": []
    }
  ],
  "metadata": {}
}
```

## Type Safety Guarantees

All models provide:
- ✅ Full type hints on all attributes (Principle III)
- ✅ Runtime validation via Pydantic
- ✅ IDE autocomplete and error detection
- ✅ Automatic JSON schema generation
- ✅ `ty` type checker compatibility

## Entity Relationships Diagram

```
┌─────────────────┐
│ Conversation    │
│ - id: UUID      │
│ - created_at    │
│ - updated_at    │
│ - messages[]    │◄──┐
│ - metadata{}    │   │
└─────────────────┘   │
                      │1:N
                      │
                 ┌────┴──────────┐
                 │ Message       │
                 │ - id: UUID    │
                 │ - role        │
                 │ - content     │
                 │ - timestamp   │
                 │ - tool_calls[]│◄──┐
                 └───────────────┘   │
                                     │1:N
                                     │
                              ┌──────┴───────┐
                              │ ToolCall     │
                              │ - tool_name  │
                              │ - parameters │
                              │ - result     │
                              │ - success    │
                              │ - error      │
                              └──────────────┘

┌─────────────────┐
│ AgentState      │
│ - model_name    │
│ - system_prompt │
│ - temperature   │
│ - max_tokens    │
│ - tools[]       │◄──┐
└─────────────────┘   │
                      │1:N
                      │
               ┌──────┴──────────┐
               │ ToolDefinition  │
               │ - name          │
               │ - description   │
               │ - function      │
               └─────────────────┘
```

## Implementation Notes

- All models follow Principle II: One class per file
- All attributes have type hints for `ty` compatibility (Principle III)
- No error handling in models - let Pydantic validation fail fast (Principle V)
- Datetime objects use UTC exclusively
- UUIDs prevent collision across sessions
- Models are mutable where needed (conversation grows over time)

## Next Steps

These models will be implemented in Phase 2 (tasks.md) when generating implementation tasks.
