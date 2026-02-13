"""Main chat interface for the CLI tool."""
from typing import Optional
from pathlib import Path
from src.models.conversation import Conversation
from src.models.message import Message, MessageRole
from src.models.config import Config
from src.services.agent_service import AgentService
from src.services.persistence_service import PersistenceService
from src.services.config_service import ConfigService
from src.cli.display import DisplayService


class ChatInterface:
    """Main CLI interface for chat interactions."""

    def __init__(
        self,
        config: Config,
        config_service: ConfigService,
        cli_args: dict,
        load_conversation: Optional[str] = None
    ):
        """Initialize chat interface.

        Args:
            config: Configuration object with all settings
            config_service: ConfigService for reset operations
            cli_args: CLI arguments for tracking source of settings
            load_conversation: Optional path to conversation file to load
        """
        self.config = config
        self.config_service = config_service
        self.cli_args = cli_args
        self.agent_service = AgentService(
            model_name=config.model,
            temperature=config.temperature,
            max_tokens=config.max_tokens
        )
        self.display = DisplayService()
        self.persistence = PersistenceService(conversations_dir=config.save_directory)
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

                # Check for settings command
                if user_input.lower() == "settings":
                    self.display.display_settings(self.config, self.cli_args)
                    continue

                # Check for reset settings command
                if user_input.lower() == "reset settings":
                    try:
                        self.config_service.reset_config()
                        self.display.display_info(
                            "Settings reset to defaults. Changes will take effect on next launch."
                        )
                    except Exception as e:
                        self.display.display_error(f"Error resetting settings: {e}")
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
- save: Save conversation to file
- settings: Display current configuration
- reset settings: Reset configuration to defaults (takes effect on next launch)
- help: Show this help message"""
        self.display.display_info(help_text)
