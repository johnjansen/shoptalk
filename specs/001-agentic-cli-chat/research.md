# Research: Agentic CLI Chat Tool

**Feature**: 001-agentic-cli-chat
**Date**: 2026-02-13
**Status**: Complete

## Overview

This document captures technical decisions and research findings for implementing a multi-turn agentic CLI chat tool using Python, pydantic-ai, and Ollama.

## Technology Decisions

### Decision 1: Agent Framework - Pydantic-AI

**Decision**: Use pydantic-ai as the agent framework for building the conversational AI agent.

**Rationale**:
- **Type Safety**: Pydantic-AI provides first-class support for Pydantic models, aligning perfectly with Constitution Principle III (Type Safety via ty). All agent inputs/outputs are type-checked.
- **Tool Integration**: Built-in support for function calling/tool use, which is essential for User Story 2 (Agent Tool Execution)
- **LLM Agnostic**: Can work with multiple LLM providers including Ollama, giving flexibility
- **Python-Native**: Idiomatic Python API that leverages type hints and modern Python features
- **Minimal Boilerplate**: Less code than building from scratch or using more complex frameworks

**Alternatives Considered**:
- **LangChain**: More feature-rich but much heavier, adds unnecessary complexity for a prototype (violates Principle I: Prototype Velocity)
- **Custom Implementation**: Would require implementing conversation state management, tool calling protocol from scratch - reinventing the wheel
- **AutoGen**: Focused on multi-agent scenarios, overkill for single-agent chat

**Best Practices**:
- Define agent tools using type-annotated Python functions
- Use Pydantic models for all data structures passed to/from agent
- Leverage pydantic-ai's conversation history management
- Keep agent system prompts clear and focused

### Decision 2: LLM Provider - Ollama

**Decision**: Use Ollama for local LLM inference via ollama-python client library.

**Rationale**:
- **Local Execution**: No API keys or external dependencies, works offline
- **Fast Iteration**: Prototype can run immediately without cloud setup
- **Cost**: Free, no per-token charges during development
- **Privacy**: All data stays local (important for prototype experimentation)
- **Model Flexibility**: Easy to switch between models (llama2, mistral, codellama, etc.)
- **Simple API**: Clean Python client that integrates well with pydantic-ai

**Alternatives Considered**:
- **OpenAI API**: Requires API key management, costs money, external dependency
- **Anthropic Claude**: Same issues as OpenAI
- **Hugging Face Transformers**: Lower-level, would require more plumbing code

**Best Practices**:
- Use ollama-python library for client interactions
- Configure model selection (default to llama2 or mistral)
- Set reasonable temperature and max_tokens parameters
- Handle Ollama connection errors with fail-fast (Principle V)

**Requirements**:
- User must have Ollama installed locally (`brew install ollama` on macOS)
- Must have at least one model pulled (`ollama pull llama2`)

### Decision 3: Conversation Persistence - JSON Files

**Decision**: Store conversation history as JSON files in a local `.conversations/` directory.

**Rationale**:
- **Simplicity**: No database setup required (Principle I: Prototype Velocity)
- **Human-Readable**: JSON is easy to inspect and debug
- **Pydantic Integration**: Pydantic models serialize to/from JSON natively
- **Version Control Friendly**: Text-based format can be checked into git if needed
- **No Schema Migration**: Prototype can evolve without database migrations

**Alternatives Considered**:
- **SQLite**: Adds database complexity, overkill for simple conversation storage
- **Pickle**: Not human-readable, more fragile to code changes
- **Plain Text**: Would require custom parsing, no structure validation

**File Format**:
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2026-02-13T10:30:00Z",
  "messages": [
    {
      "role": "user",
      "content": "What is Python?",
      "timestamp": "2026-02-13T10:30:05Z"
    },
    {
      "role": "assistant",
      "content": "Python is a high-level programming language...",
      "timestamp": "2026-02-13T10:30:08Z",
      "tool_calls": []
    }
  ]
}
```

**Best Practices**:
- Use UUID for session_id (avoid collisions)
- Store timestamps in ISO 8601 format
- Include tool call information in message metadata
- Use Pydantic's `.model_dump_json()` and `.model_validate_json()` for serialization

### Decision 4: Tool Architecture

**Decision**: Implement tools as Python functions decorated with pydantic-ai's tool system, each in its own file following Principle II (One Class Per File).

**Rationale**:
- **Pydantic-AI Native**: Framework has built-in support for tool registration
- **Type Safety**: Function signatures provide automatic schema generation for the agent
- **Testable**: Each tool is an independent unit (even if we don't write tests for prototype)
- **Extensible**: Easy to add new tools by creating new Python files

**Tool Structure**:
```python
# src/tools/file_tool.py
from pydantic import BaseModel, Field

class FileReadInput(BaseModel):
    path: str = Field(description="Path to file to read")

class FileReadOutput(BaseModel):
    content: str
    success: bool

def read_file(input: FileReadInput) -> FileReadOutput:
    """Read contents of a file from the filesystem."""
    with open(input.path, 'r') as f:
        return FileReadOutput(content=f.read(), success=True)
```

**Initial Tools** (User Story 2):
- `file_tool.py`: Read/write file operations
- `code_exec_tool.py`: Execute Python code in sandboxed environment
- Additional tools can be added later without refactoring

**Best Practices**:
- Use Pydantic models for all tool inputs and outputs
- Include clear docstrings (agent uses these for tool selection)
- Let errors bubble up (Principle V: Fail Fast)
- Return structured output, not just strings

### Decision 5: CLI Interface - Rich Library

**Decision**: Use the `rich` library for terminal formatting and user interaction.

**Rationale**:
- **Beautiful Output**: Syntax highlighting, colored text, markdown rendering
- **Progress Indicators**: Can show "thinking..." spinners during LLM calls
- **Tables**: Can display tool execution results in structured format
- **Minimal Code**: High-level API requires little code for good UX
- **Wide Adoption**: Well-maintained, popular library

**Alternatives Considered**:
- **Plain print()**: Works but very bare-bones, poor UX
- **Click**: More for command structure, doesn't help with output formatting
- **Textual**: Full TUI framework, way too heavy for this prototype

**Best Practices**:
- Use `rich.console.Console` for all output
- Use `rich.markdown` for rendering agent responses
- Use `rich.status` for showing "thinking..." during LLM calls
- Use `rich.panel` for highlighting tool execution results

## Architecture Patterns

### Conversation Flow

1. User launches CLI → `chat_interface.py` entry point
2. CLI prompts for user input
3. User message added to conversation history
4. `agent_service.py` sends conversation context to pydantic-ai agent
5. Pydantic-ai agent calls Ollama via `ollama_client.py`
6. If agent wants to use tool → tool execution → result back to agent
7. Agent generates response
8. Response displayed via `display.py` (rich formatting)
9. Loop back to step 2

### Data Flow

```
User Input → Message → Conversation → Agent Service → Pydantic-AI Agent
                                                            ↓
                                                       Ollama LLM
                                                            ↓
                                                       Response
                                                            ↓
                                                      (Tool Call?)
                                                            ↓
                                                    Tool Execution
                                                            ↓
                                                    Final Response
                                                            ↓
                                               Display (rich formatting)
```

### State Management

- **In-Memory**: Conversation held in memory during session (list of Message objects)
- **Persistence**: Triggered explicitly by user command or on exit
- **Loading**: Conversation loaded from JSON at session start if requested
- **No Database**: All state is either in memory or JSON files

## Dependencies

### Core Dependencies (managed via uv)
- `pydantic-ai`: Agent framework
- `ollama-python`: Ollama client library
- `pydantic`: Data validation and serialization
- `rich`: Terminal formatting
- `python-dateutil`: Timestamp handling

### Development Dependencies
- `ty` or `mypy`: Type checking (Principle III)
- `black`: Code formatting (optional)

### System Requirements
- Python 3.11+
- Ollama installed and running locally
- At least one Ollama model pulled (e.g., llama2, mistral)

## Open Questions - RESOLVED

All technical decisions finalized. No clarifications needed for implementation.

## Next Steps

Proceed to Phase 1:
- Create `data-model.md` with detailed Pydantic model definitions
- Create `quickstart.md` with setup and usage instructions
- Contracts not applicable (CLI tool, no API endpoints)
