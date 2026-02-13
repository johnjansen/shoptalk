# Tasks: Agentic CLI Chat Tool

**Input**: Design documents from `/specs/001-agentic-cli-chat/`
**Prerequisites**: plan.md (required), spec.md (required), data-model.md, research.md, quickstart.md

**Tests**: This is a PROTOTYPE project (Constitution Principle I: Prototype Velocity). NO tests are required or expected. Validation happens through manual experimentation and fail-fast behavior during development.

**Organization**: Tasks are grouped by user story to enable independent implementation and manual validation of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/` at repository root
- Paths shown below use single project structure per plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Initialize Python project with uv in repository root
- [X] T002 Create pyproject.toml with project metadata (name: shoptalk, version: 0.1.0, requires-python: ">=3.11")
- [X] T003 [P] Add pydantic dependency to pyproject.toml (version: ^2.0)
- [X] T004 [P] Add pydantic-ai dependency to pyproject.toml
- [X] T005 [P] Add ollama-python dependency to pyproject.toml (pip name: ollama)
- [X] T006 [P] Add rich dependency to pyproject.toml (version: ^13.0)
- [X] T007 Run uv sync to install dependencies and generate uv.lock file
- [X] T008 Create .gitignore file with Python patterns (__pycache__/, *.pyc, .venv/, venv/, dist/, *.egg-info/, .DS_Store, *.swp, .conversations/, uv.lock should be committed)
- [X] T009 Create src/ directory structure (src/models/, src/tools/, src/services/, src/cli/)
- [X] T010 Create empty __init__.py files in src/ and all subdirectories for Python package structure

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T011 [P] Create src/models/message.py with MessageRole enum, ToolCall model, and Message model per data-model.md
- [X] T012 [P] Create src/models/conversation.py with Conversation model including add_message(), get_context_messages(), and message_count() methods
- [X] T013 [P] Create src/models/agent_state.py with ToolDefinition and AgentState models including register_tool() and get_tool() methods
- [X] T014 Create src/services/ollama_client.py with OllamaClient class wrapping ollama-python library for LLM calls
- [X] T015 Run ty type checker on src/models/ to verify type hints (Constitution Principle III)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Basic Multi-Turn Conversation (Priority: P1) 🎯 MVP

**Goal**: Enable multi-turn conversation with context retention where agent remembers prior exchanges

**Independent Validation**: Launch tool, send multiple related messages (e.g., "What is Python?", "Show me an example"), verify agent responses reference prior context, exit with "quit"

### Implementation for User Story 1

- [X] T016 [P] [US1] Create src/services/agent_service.py with AgentService class using pydantic-ai for agent orchestration
- [X] T017 [P] [US1] Create src/cli/display.py with DisplayService class using rich library for terminal formatting (Console, Markdown, Panel)
- [X] T018 [US1] Implement send_message() method in AgentService that takes user message and conversation history, calls Ollama via OllamaClient, returns agent response
- [X] T019 [US1] Implement display_welcome() method in DisplayService showing welcome panel with instructions (exit, quit, save commands)
- [X] T020 [US1] Implement display_message() method in DisplayService for formatting user and agent messages with role indicators
- [X] T021 [US1] Create src/cli/chat_interface.py with ChatInterface class as main CLI entry point
- [X] T022 [US1] Implement run() method in ChatInterface: initialize Conversation, display welcome, enter input loop
- [X] T023 [US1] Implement input loop in ChatInterface: read user input, check for exit commands, create Message, add to Conversation, call AgentService, display response
- [X] T024 [US1] Add command detection in ChatInterface for "exit" and "quit" commands to end session gracefully
- [X] T025 [US1] Create __main__.py entry point that instantiates ChatInterface and calls run()

**Checkpoint**: At this point, User Story 1 should be fully functional and manually validatable (launch, converse with context, exit)

---

## Phase 4: User Story 2 - Agent Tool Execution (Priority: P2)

**Goal**: Enable agent to autonomously execute tools (file operations, code execution) and display tool usage transparently

**Independent Validation**: Ask agent to perform tool-requiring task (e.g., "create file test.txt with content 'hello'"), observe tool execution and result display

### Implementation for User Story 2

- [X] T026 [P] [US2] Create src/tools/base_tool.py with BaseTool abstract base class defining tool interface (name, description, execute method)
- [X] T027 [P] [US2] Create src/tools/file_tool.py with FileReadTool and FileWriteTool classes for file operations
- [X] T028 [US2] Implement read_file function in file_tool.py that takes file path, reads content, returns FileReadOutput Pydantic model
- [X] T029 [US2] Implement write_file function in file_tool.py that takes file path and content, writes file, returns FileWriteOutput Pydantic model
- [X] T030 [US2] Update AgentService to register file tools with pydantic-ai agent using register_tool() from AgentState
- [X] T031 [US2] Update send_message() in AgentService to enable tool calling and capture tool invocation details
- [X] T032 [US2] Create display_tool_call() method in DisplayService using rich Panel to show tool name, parameters, and result with success/error indicators
- [X] T033 [US2] Update ChatInterface input loop to check for tool calls in agent response and display them via display_tool_call()
- [X] T034 [US2] Add ToolCall tracking to Message when agent invokes tools (update message.tool_calls list)

**Checkpoint**: Tool execution working - agent can call file tools, results displayed to user

---

## Phase 5: User Story 3 - Conversation Persistence (Priority: P3)

**Goal**: Enable saving conversation history to JSON file and loading it in future sessions

**Independent Validation**: Have conversation, type "save", see confirmation with file path, exit, relaunch with --load flag, verify history restored and context available

### Implementation for User Story 3

- [X] T035 [P] [US3] Create .conversations/ directory in repository root for storing conversation JSON files
- [X] T036 [US3] Create src/services/persistence_service.py with PersistenceService class
- [X] T037 [US3] Implement save_conversation() method in PersistenceService using Conversation.model_dump_json() to serialize to .conversations/{id}.json
- [X] T038 [US3] Implement load_conversation() method in PersistenceService using Conversation.model_validate_json() to deserialize from file
- [X] T039 [US3] Add "save" command detection in ChatInterface that calls PersistenceService.save_conversation() and displays confirmation with file path
- [X] T040 [US3] Add --load command-line argument to ChatInterface using argparse for loading conversation file path
- [X] T041 [US3] Update ChatInterface.run() to check for --load arg at startup and load conversation via PersistenceService if provided
- [X] T042 [US3] Verify loaded conversations maintain full context by sending follow-up message referencing previous conversation content

**Checkpoint**: All user stories should now be independently functional (basic chat, tool use, persistence all working)

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T043 [P] Create README.md in repository root with quick start instructions from quickstart.md
- [X] T044 [P] Add --model command-line argument to ChatInterface for selecting Ollama model (default: llama2)
- [X] T045 [P] Add --temperature command-line argument to ChatInterface for LLM temperature setting (default: 0.7)
- [X] T046 [P] Update display_welcome() to show current model and available commands
- [X] T047 Add "help" command to ChatInterface that displays available commands (exit, quit, save, help)
- [X] T048 Run ty type checker on all src/ files to verify Constitution Principle III compliance
- [X] T049 Run uv sync to ensure uv.lock is up to date (commit per Constitution Principle IV)
- [ ] T050 Manual validation: Run complete user journey for each user story (US1, US2, US3) and verify success criteria

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Extends US1 but US1 need not be complete
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Independent of US1/US2 functionality

### Within Each User Story

- Models before services
- Services before CLI components
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T003-T006)
- All Foundational model creation tasks marked [P] can run in parallel (T011-T013)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Within Phase 6 Polish, all [P] tasks can run in parallel (T043-T046)

---

## Parallel Example: Foundational Models

```bash
# Launch all foundational models together:
Task: "Create src/models/message.py with MessageRole, ToolCall, Message"
Task: "Create src/models/conversation.py with Conversation model"
Task: "Create src/models/agent_state.py with ToolDefinition, AgentState"

# Then proceed to ollama_client
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T010)
2. Complete Phase 2: Foundational (T011-T015) - CRITICAL
3. Complete Phase 3: User Story 1 (T016-T025)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Manually verify: multi-turn conversation with context retention, graceful exit

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Manual validation → MVP working!
3. Add User Story 2 → Manual validation → Tool execution working
4. Add User Story 3 → Manual validation → Persistence working
5. Polish phase → Final validation

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and manually validatable
- No automated tests required (Constitution Principle I: Prototype Velocity)
- Commit after each task or logical group
- Stop at any checkpoint to manually validate story independently
- Type checking with ty required before any commit (Constitution Principle III)
- All dependencies managed via uv (Constitution Principle IV)
- Let errors bubble up, no defensive coding (Constitution Principle V: Fail Fast)
