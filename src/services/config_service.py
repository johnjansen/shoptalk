"""Configuration service for managing settings persistence."""
from pathlib import Path
from typing import Optional
import tomli
import tomli_w
from src.models.config import Config


class ConfigService:
    """Manages configuration file lifecycle (load, save, reset, merge).

    Handles TOML file operations for ~/.shoptalk/config.toml including
    automatic directory creation, default initialization, and CLI arg merging.
    """

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration service.

        Args:
            config_path: Optional custom path to config file.
                        Defaults to ~/.shoptalk/config.toml
        """
        if config_path is None:
            self.config_dir = Path.home() / ".shoptalk"
            self.config_path = self.config_dir / "config.toml"
        else:
            self.config_path = config_path
            self.config_dir = config_path.parent

    def load_config(self) -> Config:
        """Load configuration from file, creating defaults if missing.

        Returns:
            Config instance with loaded or default values

        Raises:
            tomli.TOMLDecodeError: If config file has invalid TOML syntax
            pydantic.ValidationError: If config values fail validation
        """
        # Config file doesn't exist - create with defaults
        if not self.config_path.exists():
            self.config_dir.mkdir(parents=True, exist_ok=True)
            default_config = Config()
            config_data = tomli_w.dumps(default_config.model_dump())
            self.config_path.write_bytes(config_data.encode())
            return default_config

        # Load existing config file
        config_bytes = self.config_path.read_bytes()
        toml_data = tomli.loads(config_bytes.decode())
        return Config(**toml_data)

    def save_config(self, config: Config) -> None:
        """Write configuration to file (overwrite existing).

        Args:
            config: Config instance to serialize and save

        Raises:
            OSError: If file cannot be written (permissions, disk full, etc.)
        """
        self.config_dir.mkdir(parents=True, exist_ok=True)
        config_data = tomli_w.dumps(config.model_dump())
        self.config_path.write_bytes(config_data.encode())

    def reset_config(self) -> Config:
        """Reset configuration file to default values.

        Returns:
            Config instance with default values

        Raises:
            OSError: If file cannot be written
        """
        default_config = Config()
        self.save_config(default_config)
        return default_config

    def merge_cli_args(self, config: Config, cli_args: dict) -> Config:
        """Merge CLI arguments over config values (CLI priority).

        Args:
            config: Base configuration from file
            cli_args: Dictionary of CLI arguments (argparse results)

        Returns:
            New Config instance with CLI overrides applied

        Raises:
            pydantic.ValidationError: If merged values fail validation
        """
        config_dict = config.model_dump()
        # Filter out None values (unspecified CLI args)
        overrides = {k: v for k, v in cli_args.items() if v is not None}
        merged = {**config_dict, **overrides}
        return Config(**merged)
