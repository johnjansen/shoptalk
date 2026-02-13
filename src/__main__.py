"""Entry point for the agentic CLI chat tool."""
import sys
import argparse
from src.cli.chat_interface import ChatInterface


def main() -> None:
    """Main entry point for the CLI tool."""
    parser = argparse.ArgumentParser(
        description="Agentic CLI Chat Tool - Multi-turn conversation with local LLMs"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="llama2",
        help="Ollama model to use (default: llama2)"
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="LLM temperature 0.0-2.0 (default: 0.7)"
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=1000,
        help="Maximum tokens to generate (default: 1000)"
    )
    parser.add_argument(
        "--load",
        type=str,
        default=None,
        help="Load conversation from file (provide path to .json file)"
    )

    args = parser.parse_args()

    # Create and run chat interface
    chat = ChatInterface(
        model_name=args.model,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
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
