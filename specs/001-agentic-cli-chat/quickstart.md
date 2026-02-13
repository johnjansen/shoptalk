# Quick Start Guide: Agentic CLI Chat Tool

**Feature**: 001-agentic-cli-chat
**Date**: 2026-02-13

## Prerequisites

Before you can run the agentic CLI chat tool, you need:

1. **Python 3.11 or higher**
   ```bash
   python --version  # Should show 3.11+
   ```

2. **uv package manager** (Constitution Principle IV)
   ```bash
   # Install uv if not already installed
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Ollama installed and running**
   ```bash
   # macOS
   brew install ollama

   # Linux
   curl -fsSL https://ollama.com/install.sh | sh

   # Start Ollama service
   ollama serve
   ```

4. **At least one Ollama model downloaded**
   ```bash
   # Pull a model (choose one)
   ollama pull llama2      # General purpose (recommended for start)
   ollama pull mistral     # Alternative, similar performance
   ollama pull codellama   # Better for code-related tasks

   # Verify model is available
   ollama list
   ```

## Installation

1. **Clone and navigate to project**
   ```bash
   cd /path/to/shoptalk
   git checkout 001-agentic-cli-chat
   ```

2. **Install dependencies with uv**
   ```bash
   uv sync
   ```

3. **Verify installation**
   ```bash
   uv run ty src/  # Type check should pass (Principle III)
   ```

## Basic Usage

### Starting a New Conversation

Launch the chat tool:

```bash
uv run python src/cli/chat_interface.py
```

You'll see a welcome message and prompt:

```
╭─────────────────────────────────────────╮
│  Agentic CLI Chat Tool                  │
│  Type 'exit' or 'quit' to leave         │
│  Type 'save' to save conversation       │
│  Type 'help' for more commands          │
╰─────────────────────────────────────────╯

You:
```

### Having a Conversation

Simply type your messages and the agent will respond:

```
You: What is Python?

Agent: Python is a high-level, interpreted programming language known for its
clean syntax and readability. It was created by Guido van Rossum and first
released in 1991...

You: Can you show me a simple example?

Agent: Sure! Here's a classic "Hello World" example in Python:

```python
print("Hello, World!")
```

This demonstrates Python's simple, readable syntax. Just one line to print text!

You: Thanks!

Agent: You're welcome! Feel free to ask if you have more questions about Python.
```

Notice how the agent remembers the context ("simple example" refers back to Python discussion).

### Using Agent Tools (User Story 2)

Ask the agent to perform actions:

```
You: Can you create a file called test.txt with the content "Hello from agent"?

Agent: I'll create that file for you.

[Tool: file_write]
  Parameters: {path: "test.txt", content: "Hello from agent"}
  Result: ✓ File created successfully

I've created test.txt with the content "Hello from agent".

You: Now read it back to me

Agent: Let me read the file contents.

[Tool: file_read]
  Parameters: {path: "test.txt"}
  Result: ✓ Content retrieved

The file contains: "Hello from agent"
```

The tool execution is transparently displayed so you can see what the agent did.

### Saving Conversations (User Story 3)

Save your conversation to continue later:

```
You: save

Agent: Conversation saved to .conversations/550e8400-e29b-41d4-a716-446655440000.json
```

### Loading Previous Conversations

Load a saved conversation when starting:

```bash
uv run python src/cli/chat_interface.py --load .conversations/550e8400-e29b-41d4-a716-446655440000.json
```

The conversation history will be restored and the agent will remember all previous context.

### Exiting

To end the session:

```
You: exit

Agent: Goodbye! Chat session ended.
```

Or press `Ctrl-C` for immediate exit.

## Available Commands

Special commands you can type during a conversation:

| Command | Description |
|---------|-------------|
| `exit` or `quit` | End the chat session |
| `save` | Save conversation to .conversations/ directory |
| `help` | Show available commands |
| `clear` | Clear the screen (keeps conversation history) |
| `history` | Show all messages in current conversation |
| `model <name>` | Switch to different Ollama model (e.g., `model mistral`) |

## Configuration

### Changing the Model

Switch models during a conversation:

```
You: model codellama

Agent: Switched to model: codellama
```

Or specify at launch:

```bash
uv run python src/cli/chat_interface.py --model mistral
```

### Adjusting Temperature

Higher temperature = more creative/random responses. Lower = more focused/deterministic.

```bash
uv run python src/cli/chat_interface.py --temperature 0.9
```

Default is 0.7 (balanced).

## Available Tools

The agent has access to these tools (User Story 2):

1. **file_read**: Read contents of a file
   - Example: "Read the contents of README.md"

2. **file_write**: Create or overwrite a file
   - Example: "Create a file called notes.txt with my todo list"

3. **code_exec**: Execute Python code (sandboxed)
   - Example: "Calculate the factorial of 10 using Python"

More tools can be added by creating new files in `src/tools/`.

## File Locations

- **Conversations**: Saved to `.conversations/` directory as JSON files
- **Logs**: No logging in prototype (fail fast principle)
- **Configuration**: No persistent config file (command-line args only)

## Troubleshooting

### "Cannot connect to Ollama"

Make sure Ollama service is running:

```bash
ollama serve
```

Should show: `Listening on 127.0.0.1:11434`

### "Model not found"

Pull the model you're trying to use:

```bash
ollama pull llama2
```

### "Type check errors with ty"

Fix type hints in your code. All functions must have type annotations (Constitution Principle III).

```bash
uv run ty src/ --check
```

### Conversation file corrupted

If loading fails with JSON parse error, the file is corrupted. Start a new conversation (prototype fail-fast behavior per Principle V).

## Example Sessions

### Session 1: Basic Conversation (User Story 1)

```
You: What are the key features of Python?

Agent: Python's key features include:
1. Simple, readable syntax
2. Dynamic typing
3. Extensive standard library
4. Cross-platform compatibility
5. Large ecosystem of third-party packages

You: Tell me more about #2

Agent: Dynamic typing in Python means you don't need to declare variable types
explicitly. The type is determined at runtime. For example:

x = 5        # x is an integer
x = "hello"  # now x is a string - this is perfectly valid

This makes Python flexible but can lead to type-related bugs, which is why
type hints are recommended for larger projects.
```

### Session 2: Tool Usage (User Story 2)

```
You: Create a Python script that prints hello world

Agent: I'll create a hello.py file for you.

[Tool: file_write]
  Parameters: {path: "hello.py", content: "print('Hello, World!')"}
  Result: ✓ File created

I've created hello.py with a simple hello world script.

You: Now run it

Agent: Let me execute that script.

[Tool: code_exec]
  Parameters: {code: "exec(open('hello.py').read())"}
  Result: ✓ Execution completed
  Output: Hello, World!

The script ran successfully and printed "Hello, World!"
```

### Session 3: Persistence (User Story 3)

```
# First session
You: I'm working on a Python project about data analysis
Agent: Great! What kind of data are you analyzing?
You: save
Agent: Saved to .conversations/abc123.json
You: exit

# Later session (load saved conversation)
$ uv run python src/cli/chat_interface.py --load .conversations/abc123.json

[Conversation loaded: 2 messages]

You: What libraries do you recommend?

Agent: For the data analysis project you mentioned, I recommend:
- pandas for data manipulation
- numpy for numerical computing
- matplotlib or seaborn for visualization

[Agent remembers the earlier context about "data analysis project"]
```

## Performance Expectations (Success Criteria)

Based on SC-001 through SC-006:

- ✓ Context retained across 10+ message exchanges
- ✓ Responses appear within 5 seconds (typical query)
- ✓ Tool usage accuracy: ~90% on clear requests
- ✓ Conversation save/load preserves all history
- ✓ Tool execution transparently displayed
- ✓ Sessions run 30+ minutes without issues

## Development Mode

When developing the tool:

```bash
# Type check before committing (required by Principle III)
uv run ty src/

# Format code (optional for prototype)
uv run black src/

# Run the tool in dev mode
uv run python -m src.cli.chat_interface
```

## Constitution Compliance

This tool follows ShopTalk Constitution v1.0.0:

- ✅ **Prototype Velocity**: No tests, fast iteration
- ✅ **One Class Per File**: Each Python file has one class
- ✅ **Type Safety**: Full type hints, passes `ty` checks
- ✅ **Modern Tooling**: Uses `uv` for all dependencies
- ✅ **Fail Fast**: Errors bubble up immediately, no defensive code

## Next Steps

1. Try having a multi-turn conversation (User Story 1)
2. Ask the agent to use tools (User Story 2)
3. Save and load a conversation (User Story 3)
4. Explore different Ollama models
5. Add custom tools by creating new files in `src/tools/`

## Getting Help

For issues or questions about this tool, refer to:
- **Specification**: `specs/001-agentic-cli-chat/spec.md`
- **Implementation Plan**: `specs/001-agentic-cli-chat/plan.md`
- **Data Model**: `specs/001-agentic-cli-chat/data-model.md`
