# Implementation Plan: Agentic CLI Chat Tool

**Branch**: `001-agentic-cli-chat` | **Date**: 2026-02-13 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-agentic-cli-chat/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a command-line interface chat tool that enables multi-turn conversations with an AI agent powered by local LLMs via Ollama. The agent maintains conversation context, can autonomously execute tools (file operations, code execution), and supports saving/loading conversation history. Implementation uses Python 3.11+ with pydantic-ai for agent framework and ollama for local LLM inference.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: pydantic-ai (agent framework), ollama-python (LLM client), pydantic (data validation), rich (terminal formatting)
**Storage**: JSON files for conversation persistence (local filesystem)
**Testing**: None (prototype - Constitution Principle I)
**Target Platform**: macOS/Linux/Windows CLI environments
**Project Type**: single (CLI application)
**Performance Goals**: <5s response time for typical agent queries (SC-002), support 30+ minute sessions without degradation (SC-006)
**Constraints**: Requires local Ollama installation, single-user/single-session (no concurrency), conversation context limited by LLM context window
**Scale/Scope**: Single-user prototype tool, ~2000 lines of code, 10+ consecutive message exchanges with context retention (SC-001)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Prototype Requirements** (per ShopTalk Constitution v1.0.0):
- [X] One class per file architecture confirmed (Principle II) - Each model/service/tool in separate file
- [X] All function signatures will include type hints (Principle III) - Pydantic models enforce type safety
- [X] `uv` configured for dependency management (Principle IV) - Will use uv for all package management
- [X] `ty` configured for type checking (Principle III) - Will run ty before commits
- [X] No test infrastructure required (Principle I - Prototype Velocity) - No tests planned
- [X] No error handling framework required (Principle V - Fail Fast) - Let exceptions bubble up

**Notes**:
- Tests are NOT required for this prototype (Constitution Principle I)
- Error trapping is NOT required; code should fail fast (Constitution Principle V)
- Complexity justification NOT required for prototype features
- All constitutional requirements satisfied - proceeding to Phase 0

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
shoptalk/
├── src/
│   ├── models/
│   │   ├── conversation.py      # Conversation entity (Principle II: one class per file)
│   │   ├── message.py           # Message entity
│   │   └── agent_state.py       # Agent state management
│   ├── tools/
│   │   ├── file_tool.py         # File operations tool
│   │   ├── code_exec_tool.py    # Code execution tool
│   │   └── base_tool.py         # Tool base class
│   ├── services/
│   │   ├── agent_service.py     # Pydantic-AI agent orchestration
│   │   ├── ollama_client.py     # Ollama LLM client wrapper
│   │   └── persistence_service.py # Conversation save/load
│   └── cli/
│       ├── chat_interface.py    # Main CLI entry point
│       └── display.py           # Rich terminal formatting
├── pyproject.toml               # Project config + dependencies (managed by uv)
├── uv.lock                      # Lock file (committed per Principle IV)
└── README.md                    # Quick start guide

# Note: No tests/ directory - this is a prototype (Constitution Principle I)
```

**Structure Decision**: Using single project structure (Option 1) as this is a standalone CLI tool. The `src/` directory is organized by responsibility:
- `models/`: Pydantic models for data entities (Conversation, Message, AgentState)
- `tools/`: Tool implementations that the agent can invoke
- `services/`: Business logic and external integrations (agent, ollama, persistence)
- `cli/`: User interface and terminal interaction

Each Python file contains exactly one class (Principle II), with type hints throughout (Principle III).

## Complexity Tracking

No constitution violations - section not applicable.
## Phase 0: Research - COMPLETE ✓

**Objective**: Resolve all technical unknowns and document technology decisions.

**Artifacts Generated**:
- ✅ `research.md` - Complete technical research covering:
  - Agent Framework: pydantic-ai selected (rationale: type safety, tool integration, Python-native)
  - LLM Provider: Ollama selected (rationale: local execution, free, privacy, fast iteration)
  - Conversation Persistence: JSON files (rationale: simplicity, human-readable, no DB setup)
  - Tool Architecture: Pydantic-AI native tools with type-safe interfaces
  - CLI Interface: Rich library for beautiful terminal output

**Key Decisions**:
1. pydantic-ai for agent framework (aligns with Constitution Principle III: Type Safety)
2. Ollama for local LLM inference (no API keys, works offline)
3. JSON files for conversation storage (prototype velocity over DB complexity)
4. Rich library for terminal formatting (minimal code, great UX)

**Status**: All research questions resolved. No remaining NEEDS CLARIFICATION items.

## Phase 1: Design - COMPLETE ✓

**Objective**: Create detailed data models and usage documentation.

**Artifacts Generated**:
- ✅ `data-model.md` - Complete Pydantic model definitions:
  - Message: User/assistant messages with tool call tracking
  - Conversation: Session with ordered message history
  - AgentState: Agent configuration and tool registry
  - ToolCall/ToolDefinition: Tool invocation tracking
- ✅ `quickstart.md` - Comprehensive setup and usage guide:
  - Prerequisites (Python 3.11+, uv, Ollama)
  - Installation instructions
  - Basic usage examples
  - Tool usage examples
  - Conversation persistence examples
  - Troubleshooting guide
- ✅ `CLAUDE.md` - Agent context file updated with:
  - Python 3.11+ as language
  - pydantic-ai, ollama-python, pydantic, rich as frameworks
  - JSON files as storage
  - Single project type

**Contracts**: Not applicable (CLI tool, no API endpoints)

**Status**: All design artifacts complete. Ready for Phase 2 (task generation).

## Next Steps

Run `/speckit.tasks` to generate tasks.md with implementation tasks organized by user story:
- Phase 1: Setup (project initialization, uv config, dependencies)
- Phase 2: Foundational (base models, agent service, CLI framework)
- Phase 3: User Story 1 - Basic Multi-Turn Conversation (P1 MVP)
- Phase 4: User Story 2 - Agent Tool Execution (P2)
- Phase 5: User Story 3 - Conversation Persistence (P3)

Then run `/speckit.implement` to execute the tasks.
