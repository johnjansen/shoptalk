"""Persistence service for saving and loading conversations."""
from pathlib import Path
from typing import Optional
from src.models.conversation import Conversation


class PersistenceService:
    """Service for persisting conversations to JSON files."""

    def __init__(self, conversations_dir: str = ".conversations"):
        """Initialize persistence service.

        Args:
            conversations_dir: Directory to store conversation files
        """
        self.conversations_dir = Path(conversations_dir)
        self.conversations_dir.mkdir(exist_ok=True)

    def save_conversation(self, conversation: Conversation) -> Path:
        """Save a conversation to a JSON file.

        Args:
            conversation: Conversation to save

        Returns:
            Path to the saved file
        """
        file_path = self.conversations_dir / f"{conversation.id}.json"

        # Serialize conversation to JSON
        json_data = conversation.model_dump_json(indent=2)

        # Write to file
        file_path.write_text(json_data)

        return file_path

    def load_conversation(self, conversation_id: str) -> Conversation:
        """Load a conversation from a JSON file.

        Args:
            conversation_id: UUID of conversation to load

        Returns:
            Loaded Conversation object

        Raises:
            FileNotFoundError: If conversation file doesn't exist
            ValueError: If JSON is invalid
        """
        file_path = self.conversations_dir / f"{conversation_id}.json"

        if not file_path.exists():
            raise FileNotFoundError(f"Conversation file not found: {file_path}")

        # Read and deserialize JSON
        json_data = file_path.read_text()
        conversation = Conversation.model_validate_json(json_data)

        return conversation

    def load_conversation_from_file(self, file_path: str) -> Conversation:
        """Load a conversation from a specific file path.

        Args:
            file_path: Path to conversation JSON file

        Returns:
            Loaded Conversation object

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If JSON is invalid
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Conversation file not found: {file_path}")

        # Read and deserialize JSON
        json_data = path.read_text()
        conversation = Conversation.model_validate_json(json_data)

        return conversation

    def list_conversations(self) -> list[Path]:
        """List all saved conversation files.

        Returns:
            List of conversation file paths
        """
        return sorted(self.conversations_dir.glob("*.json"))
