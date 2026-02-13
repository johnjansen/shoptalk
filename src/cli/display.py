"""Display service for terminal formatting using rich library."""
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from src.models.message import Message, MessageRole, ToolCall
from src.models.config import Config


class DisplayService:
    """Service for formatting and displaying messages in the terminal."""

    def __init__(self):
        """Initialize display service with rich console."""
        self.console = Console()

    def display_welcome(self) -> None:
        """Display welcome panel with instructions."""
        welcome_text = """
# Agentic CLI Chat Tool

Welcome! You can now chat with an AI agent.

**Commands**:
- `exit` or `quit` - End the conversation
- `save` - Save conversation to file
- `help` - Show available commands

Type your message and press Enter to start chatting.
        """
        self.console.print(Panel(
            Markdown(welcome_text),
            title="🤖 ShopTalk",
            border_style="cyan"
        ))
        self.console.print()

    def display_message(self, message: Message) -> None:
        """Display a message with role indicator.

        Args:
            message: Message to display
        """
        if message.role == MessageRole.USER:
            self.console.print(f"[bold cyan]You:[/bold cyan] {message.content}")
        elif message.role == MessageRole.ASSISTANT:
            self.console.print(f"[bold green]Agent:[/bold green] {message.content}")
        elif message.role == MessageRole.SYSTEM:
            self.console.print(f"[bold yellow]System:[/bold yellow] {message.content}")
        self.console.print()

    def display_thinking(self) -> None:
        """Display thinking indicator while waiting for agent response."""
        self.console.print("[dim]Agent is thinking...[/dim]")

    def display_error(self, error_message: str) -> None:
        """Display an error message.

        Args:
            error_message: Error text to display
        """
        self.console.print(f"[bold red]Error:[/bold red] {error_message}")
        self.console.print()

    def display_info(self, info_message: str) -> None:
        """Display an informational message.

        Args:
            info_message: Info text to display
        """
        self.console.print(f"[bold blue]Info:[/bold blue] {info_message}")
        self.console.print()

    def display_goodbye(self) -> None:
        """Display goodbye message when exiting."""
        self.console.print("[bold cyan]Goodbye! Chat session ended.[/bold cyan]")

    def display_tool_call(self, tool_call: ToolCall) -> None:
        """Display a tool execution with parameters and result.

        Args:
            tool_call: ToolCall object with execution details
        """
        # Create status indicator
        status = "✓" if tool_call.success else "✗"
        status_color = "green" if tool_call.success else "red"

        # Format parameters
        params_str = ", ".join(f"{k}={v}" for k, v in tool_call.parameters.items())

        # Create panel content
        content = f"[bold]Tool:[/bold] {tool_call.tool_name}\n"
        content += f"[bold]Parameters:[/bold] {params_str}\n"
        content += f"[bold]Status:[/bold] [{status_color}]{status}[/{status_color}] "
        content += f"{'Success' if tool_call.success else 'Failed'}\n"

        if tool_call.result:
            content += f"[bold]Result:[/bold] {tool_call.result}"

        if tool_call.error:
            content += f"\n[bold red]Error:[/bold red] {tool_call.error}"

        self.console.print(Panel(
            content,
            title="🔧 Tool Execution",
            border_style="yellow"
        ))
        self.console.print()

    def display_settings(self, config: Config, cli_args: dict) -> None:
        """Display current settings with source indicators.

        Args:
            config: Current configuration
            cli_args: CLI arguments to determine sources
        """
        table = Table(title="Current Settings", show_header=True, header_style="bold cyan")
        table.add_column("Setting", style="cyan")
        table.add_column("Value", style="green")
        table.add_column("Source", style="yellow")

        # Determine sources for each setting
        settings = [
            ("model", config.model, "CLI" if cli_args.get("model") else "config file"),
            ("temperature", str(config.temperature), "CLI" if cli_args.get("temperature") is not None else "config file"),
            ("max_tokens", str(config.max_tokens), "CLI" if cli_args.get("max_tokens") is not None else "config file"),
            ("save_directory", config.save_directory, "config file"),
        ]

        for setting, value, source in settings:
            table.add_row(setting, value, source)

        self.console.print(table)
        self.console.print()
