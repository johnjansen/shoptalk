# ShopTalk - Agentic CLI Chat Tool

A multi-turn conversational CLI tool powered by local LLMs via Ollama, with autonomous tool execution capabilities.

## Features

- 🗨️ **Multi-Turn Conversations**: Natural conversations with full context retention
- 🔧 **Agent Tool Execution**: Autonomous file operations (read/write)
- 💾 **Conversation Persistence**: Save and load chat history
- 🎨 **Rich Terminal UI**: Beautiful formatting with syntax highlighting
- 🏠 **Local & Private**: Runs entirely on your machine via Ollama

## Prerequisites

- **Python 3.11+**
- **uv** package manager ([install](https://github.com/astral-sh/uv))
- **Ollama** ([install](https://ollama.com/))
- At least one Ollama model (e.g., `ollama pull llama2`)

## Quick Start

### Option 1: Run with uvx (No Installation Required) ⚡

```bash
# Ensure Ollama is running
ollama serve

# Pull a model if you haven't already
ollama pull llama2

# Run directly with uvx
uvx --from git+https://github.com/johnjansen/shoptalk shoptalk

# With options
uvx --from git+https://github.com/johnjansen/shoptalk shoptalk --model mistral --temperature 0.9
```

### Option 2: Clone and Install

#### 1. Install Dependencies

```bash
# Clone the repository
git clone https://github.com/johnjansen/shoptalk
cd shoptalk

# Install dependencies with uv
uv sync
```

#### 2. Start Ollama

```bash
# Ensure Ollama is running
ollama serve

# Pull a model if you haven't already
ollama pull llama2
```

#### 3. Run the Chat Tool

```bash
# Basic usage
uv run python -m src

# With custom model
uv run python -m src --model mistral

# With custom temperature
uv run python -m src --temperature 0.9

# Load a previous conversation
uv run python -m src --load .conversations/<conversation-id>.json
```

## Usage Examples

### Basic Conversation

```
You: What is Python?
Agent: Python is a high-level programming language...

You: Show me an example
Agent: Here's a simple example...
```

The agent remembers context from previous messages!

### File Operations (Tool Execution)

```
You: read README.md
[Tool: read_file]
  Parameters: path=README.md
  Status: ✓ Success
  Result: <file contents>

Agent: I've read the README file. It contains...

You: create test.txt with "Hello, World!"
[Tool: write_file]
  Parameters: path=test.txt, content=Hello, World!
  Status: ✓ Success

Agent: I've created test.txt with the content you requested.
```

### Save & Load Conversations

```
You: save
Info: Conversation saved to .conversations/<uuid>.json

# Later, reload the conversation
$ uv run python -m src --load .conversations/<uuid>.json
Info: Loaded conversation with 10 messages

You: What were we talking about?
Agent: We were discussing <previous topic>...
```

## Available Commands

| Command | Description |
|---------|-------------|
| `exit` or `quit` | End the conversation |
| `save` | Save conversation to file |
| `help` | Show available commands |

## Configuration

### Command-Line Options

```bash
uv run python -m src [OPTIONS]

Options:
  --model MODEL           Ollama model to use (default: llama2)
  --temperature FLOAT     LLM temperature 0.0-2.0 (default: 0.7)
  --max-tokens INT        Maximum tokens to generate (default: 1000)
  --load FILE            Load conversation from JSON file
```

### Available Ollama Models

```bash
# List installed models
ollama list

# Pull additional models
ollama pull mistral
ollama pull codellama
ollama pull llama2
```

## Project Structure

```
shoptalk/
├── src/
│   ├── models/          # Pydantic data models
│   │   ├── message.py
│   │   ├── conversation.py
│   │   └── agent_state.py
│   ├── tools/           # Agent tools (file ops)
│   │   ├── base_tool.py
│   │   └── file_tool.py
│   ├── services/        # Business logic
│   │   ├── agent_service.py
│   │   ├── ollama_client.py
│   │   └── persistence_service.py
│   └── cli/             # Terminal interface
│       ├── chat_interface.py
│       └── display.py
├── .conversations/      # Saved conversations
├── pyproject.toml       # Project config
└── uv.lock             # Dependency lock file
```

## Development

This project follows the **ShopTalk Constitution** for Python prototypes:

- ✅ **Prototype Velocity**: No tests, rapid iteration
- ✅ **One Class Per File**: Each file contains one class
- ✅ **Type Safety**: Full type hints with Pydantic
- ✅ **Modern Tooling**: uv for dependencies
- ✅ **Fail Fast**: No defensive error handling

### Type Checking

```bash
# Type hints are enforced by Pydantic at runtime
uv run python -m src
```

## Troubleshooting

### "Cannot connect to Ollama"

Ensure Ollama service is running:
```bash
ollama serve
```

### "Model not found"

Pull the model you're trying to use:
```bash
ollama pull llama2
```

### File operation errors

Tool execution errors will be displayed in the terminal. Check file paths and permissions.

## Success Criteria

Based on the original specification:

- ✅ Multi-turn conversations with 10+ message context retention
- ✅ Agent responses within 5 seconds (typical requests)
- ✅ Tool execution with transparent display
- ✅ Conversation save/load without data loss
- ✅ Responsive interface during 30+ minute sessions

## License

See LICENSE file for details.

## Contributing

This is a prototype project. For production use, add:
- Automated tests
- Error handling
- Input validation
- Security hardening

---

Built with ❤️ using [pydantic-ai](https://github.com/pydantic/pydantic-ai) and [Ollama](https://ollama.com/)
