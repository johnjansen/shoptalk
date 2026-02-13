"""Agent service for orchestrating pydantic-ai agent interactions."""
from typing import Optional
import re
from src.models.conversation import Conversation
from src.models.message import Message, MessageRole, ToolCall
from src.services.ollama_client import OllamaClient
from src.tools.file_tool import read_file, write_file


class AgentService:
    """Service for managing agent interactions and conversation flow."""

    def __init__(
        self,
        model_name: str = "llama2",
        temperature: float = 0.7,
        max_tokens: int = 1000
    ):
        """Initialize agent service.

        Args:
            model_name: Ollama model to use
            temperature: LLM sampling temperature
            max_tokens: Maximum tokens to generate
        """
        self.ollama_client = OllamaClient(model_name=model_name, temperature=temperature)
        self.max_tokens = max_tokens
        self.tools_enabled = True
        self.system_prompt = (
            "You are a helpful AI assistant with access to file operation tools. "
            "Provide clear, concise, and accurate responses. "
            "Remember the conversation context and refer back to previous messages when relevant. "
            "\n\nAvailable tools:"
            "\n- read_file(path): Read contents of a file"
            "\n- write_file(path, content): Write content to a file"
            "\n\nWhen the user asks you to read or write files, acknowledge the request "
            "and mention that you'll use the appropriate tool. The tool will be executed automatically."
        )

    def send_message(
        self,
        user_message: str,
        conversation: Conversation
    ) -> Message:
        """Send a user message and get agent response with conversation context.

        Args:
            user_message: The user's message text
            conversation: Current conversation for context

        Returns:
            Message object containing the agent's response
        """
        # Detect if user is asking for file operations
        tool_calls = []
        tool_results = []

        if self.tools_enabled:
            # Simple pattern matching for tool detection (prototype approach)
            # Read file pattern: "read <filename>" or "read the file <filename>"
            read_match = re.search(r'read\s+(?:the\s+)?(?:file\s+)?["\']?([^\s"\']+)["\']?', user_message, re.IGNORECASE)
            if read_match:
                file_path = read_match.group(1)
                result = read_file(file_path)
                tool_calls.append(ToolCall(
                    tool_name="read_file",
                    parameters={"path": file_path},
                    result=result.content if result.success else result.error,
                    success=result.success,
                    error=result.error
                ))
                tool_results.append(f"File read result: {result.content if result.success else result.error}")

            # Write file pattern: "create/write <filename> with <content>"
            write_match = re.search(
                r'(?:create|write)\s+(?:a\s+)?(?:file\s+)?["\']?([^\s"\']+)["\']?\s+(?:with|containing)\s+["\'](.+?)["\']',
                user_message,
                re.IGNORECASE
            )
            if write_match:
                file_path = write_match.group(1)
                content = write_match.group(2)
                result = write_file(file_path, content)
                tool_calls.append(ToolCall(
                    tool_name="write_file",
                    parameters={"path": file_path, "content": content},
                    result=f"Wrote {result.bytes_written} bytes" if result.success else result.error,
                    success=result.success,
                    error=result.error
                ))
                tool_results.append(f"File write result: {'Success' if result.success else result.error}")

        # Build message history for context
        messages = [{"role": "system", "content": self.system_prompt}]

        # Add conversation history
        for msg in conversation.get_context_messages():
            messages.append({
                "role": msg.role.value,
                "content": msg.content
            })

        # Add current user message
        messages.append({"role": "user", "content": user_message})

        # If tools were executed, add results to context
        if tool_results:
            messages.append({
                "role": "system",
                "content": f"Tool execution results: {'; '.join(tool_results)}"
            })

        # Get response from Ollama
        response = self.ollama_client.chat(
            messages=messages,
            max_tokens=self.max_tokens
        )

        # Create response message with tool calls
        agent_message = Message(
            role=MessageRole.ASSISTANT,
            content=response.content,
            tool_calls=tool_calls
        )

        return agent_message
