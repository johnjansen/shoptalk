"""Agent state management for tracking configuration and available tools."""
from typing import Callable, Optional
from pydantic import BaseModel, Field


class ToolDefinition(BaseModel):
    """Definition of a tool available to the agent."""
    name: str = Field(description="Tool identifier")
    description: str = Field(description="What the tool does (used by agent for selection)")
    function: Callable = Field(description="The Python function to execute", exclude=True)

    model_config = {"arbitrary_types_allowed": True}  # Allow Callable type


class AgentState(BaseModel):
    """Agent configuration and runtime state."""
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
        """Register a new tool with the agent."""
        self.available_tools.append(tool)

    def get_tool(self, name: str) -> Optional[ToolDefinition]:
        """Retrieve a tool by name."""
        return next((t for t in self.available_tools if t.name == name), None)
