"""Main chat interface for the CLI tool."""
from typing import Optional
from pathlib import Path
from src.models.conversation import Conversation
from src.models.message import Message, MessageRole
from src.services.agent_service import AgentService
from src.services.persistence_service import PersistenceService
from src.cli.display import DisplayService


class ChatInterface:
    """Main CLI interface for chat interactions."""

    def __init__(
        self,
        model_name: str = "llama2",
        temperature: float = 0.7,
        max_tokens: int = 1000,
        load_conversation: Optional[str] = None
    ):
        """Initialize chat interface.

        Args:
            model_name: Ollama model to use
            temperature: LLM sampling temperature
            max_tokens: Maximum tokens to generate
            load_conversation: Optional path to conversation file to load
        """
        self.agent_service = AgentService(
            model_name=model_name,
            temperature=temperature,
            max_tokens=max_tokens
        )
        self.display = DisplayService()
        self.persistence = PersistenceService()
        self.conversation: Optional[Conversation] = None
        self.load_conversation_path = load_conversation

    def run(self) -> None:
        """Main run loop for the chat interface."""
        # Initialize or load conversation
        if self.load_conversation_path:
            try:
                self.conversation = self.persistence.load_conversation_from_file(
                    self.load_conversation_path
                )
                self.display.display_info(
                    f"Loaded conversation with {self.conversation.message_count()} messages"
                )
            except FileNotFoundError as e:
                self.display.display_error(str(e))
                self.conversation = Conversation()
            except Exception as e:
                self.display.display_error(f"Error loading conversation: {e}")
                self.conversation = Conversation()
        else:
            self.conversation = Conversation()

        # Display welcome message with model info
        self.display.display_welcome()
        model_name = self.agent_service.ollama_client.model_name
        self.display.display_info(f"Using model: {model_name}")

        # Main input loop
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()

                # Check for empty input
                if not user_input:
                    continue

                # Check for exit commands
                if user_input.lower() in ["exit", "quit"]:
                    self.display.display_goodbye()
                    break

                # Check for help command
                if user_input.lower() == "help":
                    self._display_help()
                    continue

                # Check for save command
                if user_input.lower() == "save":
                    try:
                        file_path = self.persistence.save_conversation(self.conversation)
                        self.display.display_info(f"Conversation saved to {file_path}")
                    except Exception as e:
                        self.display.display_error(f"Error saving conversation: {e}")
                    continue

                # Create user message and add to conversation
                user_message = Message(
                    role=MessageRole.USER,
                    content=user_input
                )
                self.conversation.add_message(user_message)

                # Show thinking indicator
                self.display.display_thinking()

                # Get agent response
                agent_response = self.agent_service.send_message(
                    user_message=user_input,
                    conversation=self.conversation
                )

                # Add agent response to conversation
                self.conversation.add_message(agent_response)

                # Display any tool calls that were executed
                if agent_response.tool_calls:
                    for tool_call in agent_response.tool_calls:
                        self.display.display_tool_call(tool_call)

                # Display agent response
                self.display.display_message(agent_response)

            except KeyboardInterrupt:
                print()  # New line after ^C
                self.display.display_goodbye()
                break
            except Exception as e:
                # Fail fast per Constitution Principle V
                self.display.display_error(f"Unexpected error: {str(e)}")
                raise

    def _display_help(self) -> None:
        """Display available commands."""
        help_text = """Available commands:
- exit, quit: End the conversation
- save: Save conversation to file (User Story 3)
- help: Show this help message"""
        self.display.display_info(help_text)
