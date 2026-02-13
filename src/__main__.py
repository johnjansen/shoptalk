"""Entry point for the agentic CLI chat tool."""
import sys
import argparse
from src.cli.chat_interface import ChatInterface
from src.services.config_service import ConfigService


def main() -> None:
    """Main entry point for the CLI tool."""
    # Load configuration from ~/.shoptalk/config.toml (creates if missing)
    config_service = ConfigService()
    config = config_service.load_config()

    parser = argparse.ArgumentParser(
        description="Agentic CLI Chat Tool - Multi-turn conversation with local LLMs"
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help=f"Ollama model to use (default: {config.model})"
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help=f"LLM temperature 0.0-2.0 (default: {config.temperature})"
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help=f"Maximum tokens to generate (default: {config.max_tokens})"
    )
    parser.add_argument(
        "--load",
        type=str,
        default=None,
        help="Load conversation from file (provide path to .json file)"
    )
    parser.add_argument(
        "--show-settings",
        action="store_true",
        help="Display current settings and exit"
    )
    parser.add_argument(
        "--reset-config",
        action="store_true",
        help="Reset configuration to defaults and exit"
    )

    args = parser.parse_args()

    # Handle --reset-config flag
    if args.reset_config:
        config_service.reset_config()
        print(f"Configuration reset to defaults:")
        print(f"  model: {config.model}")
        print(f"  temperature: {config.temperature}")
        print(f"  max_tokens: {config.max_tokens}")
        print(f"  save_directory: {config.save_directory}")
        print(f"\nConfig file updated: {config_service.config_path}")
        sys.exit(0)

    # Handle --show-settings flag
    if args.show_settings:
        print("ShopTalk Configuration:")
        print(f"  model: {config.model} (from config file)")
        print(f"  temperature: {config.temperature} (from config file)")
        print(f"  max_tokens: {config.max_tokens} (from config file)")
        print(f"  save_directory: {config.save_directory} (from config file)")
        sys.exit(0)

    # Merge CLI arguments over config values (CLI has priority)
    cli_overrides = {
        "model": args.model,
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
    }
    final_config = config_service.merge_cli_args(config, cli_overrides)

    # Create and run chat interface
    chat = ChatInterface(
        config=final_config,
        config_service=config_service,
        cli_args=cli_overrides,
        load_conversation=args.load
    )

    try:
        chat.run()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
