# Tasks: DateTime Tool

**Input**: Design documents from `/specs/003-datetime-tool/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Tests**: This is a PROTOTYPE project (Constitution Principle I: Prototype Velocity). NO tests are required or expected. Validation happens through manual experimentation and fail-fast behavior during development.

**Organization**: Tasks are grouped by user story to enable independent implementation and validation of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1)
- Include exact file paths in descriptions

## Path Conventions

- Single project structure: `src/` at repository root
- New tools directory: `src/tools/`

---

## Phase 1: Setup (Infrastructure)

**Purpose**: Create project structure for agent tools

- [X] T001 Create src/tools/ directory for agent tools
- [X] T002 Create src/tools/__init__.py to make tools a package

**Checkpoint**: Tools directory structure ready

---

## Phase 2: User Story 1 - Current DateTime Retrieval (Priority: P1) 🎯 MVP

**Goal**: Enable agent to provide current date and time in ISO8601 format when asked

**Independent Validation**: Ask agent "What time is it?" and verify response includes ISO8601 timestamp matching current system time

### Implementation for User Story 1

- [X] T003 [US1] Create DateTimeTool class in src/tools/datetime_tool.py with execute() method
- [X] T004 [US1] Implement ISO8601 timestamp generation in DateTimeTool.execute() using datetime.now(timezone.utc).isoformat()
- [X] T005 [US1] Add Z suffix conversion (replace '+00:00' with 'Z') in DateTimeTool.execute()
- [X] T006 [US1] Add type hints to DateTimeTool class (all methods return str)
- [X] T007 [US1] Register DateTimeTool with agent service in src/services/agent_service.py or src/__main__.py
- [X] T008 [US1] Update agent to recognize time-related queries ("What time is it?", "What's the date?", etc.)

**Checkpoint**: DateTimeTool functional and integrated with agent. User can ask "What time is it?" and get ISO8601 response.

---

## Phase 3: Polish & Validation

**Purpose**: Final validation and documentation

- [X] T009 Manual validation: Ask agent "What time is it?" and verify ISO8601 format
- [X] T010 Manual validation: Ask agent "What is today's date?" and verify date extraction
- [X] T011 Manual validation: Ask agent multiple times and verify timestamps advance
- [X] T012 Manual validation: Verify timestamp accuracy (within 1 second of system clock)
- [X] T013 Manual validation: Verify execution time (<10ms) using Python time.perf_counter()
- [X] T014 Run ty type checker to verify all type hints are correct
- [X] T015 Verify DateTimeTool follows one-class-per-file principle (Constitution Principle II)

**Checkpoint**: All success criteria validated (SC-001 through SC-004)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **User Story 1 (Phase 2)**: Depends on Setup completion (needs src/tools/ directory)
- **Polish (Phase 3)**: Depends on User Story 1 completion

### Within User Story 1

Sequential execution order:
1. T003: Create DateTimeTool class skeleton
2. T004-T005: Implement execute() method logic
3. T006: Add type hints (parallel with T004-T005)
4. T007-T008: Integrate with agent (requires T003-T006 complete)

### Parallel Opportunities

- T004, T005, T006 can be done in parallel (same file, but different concerns)
- T007, T008 can be done together if agent service architecture allows
- T009-T013 (manual validation tasks) can be done in parallel
- T014-T015 (verification tasks) can be done in parallel

---

## Parallel Example: User Story 1 Core Implementation

```bash
# These tasks can be worked on in parallel:
Task T003: "Create DateTimeTool class skeleton in src/tools/datetime_tool.py"
Task T004-T006: "Implement execute() method with ISO8601 format and type hints"

# Then these integration tasks:
Task T007: "Register DateTimeTool with agent service"
Task T008: "Update agent query recognition for time-related queries"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 2: User Story 1 (T003-T008)
3. **STOP and VALIDATE**: Test DateTimeTool independently (T009-T013)
4. Type check and verify (T014-T015)
5. Deploy/demo if ready

### Single Story Feature

This feature has only one user story (P1 MVP), so implementation is straightforward:

1. **Setup** → Create tools infrastructure
2. **Implement** → Build DateTimeTool and integrate
3. **Validate** → Manual testing and verification
4. **Done** → Feature complete

No incremental delivery needed - the entire feature IS the MVP.

---

## Detailed Task Descriptions

### T001: Create src/tools/ directory

```bash
mkdir -p src/tools
```

**Why**: Organizes agent tools separately from models, services, CLI
**Validates**: Directory exists at src/tools/

---

### T002: Create src/tools/__init__.py

```python
# src/tools/__init__.py
"""Agent tools for ShopTalk."""

from src.tools.datetime_tool import DateTimeTool

__all__ = ["DateTimeTool"]
```

**Why**: Makes tools a proper Python package
**Validates**: Can import from src.tools

---

### T003: Create DateTimeTool class skeleton

```python
# src/tools/datetime_tool.py
"""DateTime tool for providing current timestamp in ISO8601 format."""

from datetime import datetime, timezone


class DateTimeTool:
    """Tool that provides current date and time in ISO8601 format."""

    def execute(self) -> str:
        """Returns current UTC datetime in ISO8601 format with Z suffix."""
        # TODO: Implement
        pass
```

**Why**: Establishes class structure following one-class-per-file principle
**Validates**: File exists, class defined, method signature present

---

### T004-T005: Implement execute() method

```python
def execute(self) -> str:
    """Returns current UTC datetime in ISO8601 format with Z suffix.

    Returns:
        str: ISO8601 formatted timestamp (e.g., "2026-02-13T22:30:45.123456Z")

    Example:
        >>> tool = DateTimeTool()
        >>> tool.execute()
        '2026-02-13T22:30:45.123456Z'
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    # Replace +00:00 with Z for standard UTC notation
    return timestamp.replace('+00:00', 'Z')
```

**Why**: Core functionality - generates ISO8601 timestamp
**Validates**: Returns string matching pattern `\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z`

---

### T006: Add type hints

Ensure all methods have complete type annotations:
- `execute(self) -> str`
- Import `from datetime import datetime, timezone`

**Why**: Constitution Principle III (Type Safety via ty)
**Validates**: `ty` passes with zero errors

---

### T007-T008: Register with agent service

Update agent service to include DateTimeTool in available tools.

**Why**: Makes tool accessible to agent for execution
**Validates**: Agent can call datetime tool when prompted

---

### T009-T013: Manual validation

Test each acceptance scenario from spec.md:
1. Ask "What is the current time?" → verify ISO8601 format
2. Ask "What is today's date?" → verify date extraction
3. Ask multiple times → verify timestamps advance
4. Verify timestamp accuracy (within 1 second)
5. Verify execution time (<10ms)

**Why**: Validates all success criteria (SC-001 through SC-004)
**Validates**: Feature meets all requirements

---

### T014-T015: Type checking and structure verification

Run `ty` and verify Constitution compliance:
- One class per file ✓
- Type hints on all methods ✓
- No error handling (fail fast) ✓

**Why**: Constitution compliance before completion
**Validates**: All gates pass

---

## Notes

- Total tasks: 15 (7 implementation, 8 validation/polish)
- Estimated time: 1-2 hours for experienced developer
- No external dependencies (Python stdlib only)
- No tests required (prototype - Constitution Principle I)
- No error handling required (fail fast - Constitution Principle V)
- Single user story makes this a straightforward implementation
- MVP = complete feature (no incremental delivery needed)

## Task Summary by Phase

- **Phase 1 (Setup)**: 2 tasks
- **Phase 2 (User Story 1)**: 6 tasks
- **Phase 3 (Polish)**: 7 tasks
- **Total**: 15 tasks

## Parallel Opportunities

- Phase 1: T001-T002 sequential (directory before package init)
- Phase 2: T004-T006 can be parallel, T007-T008 sequential after
- Phase 3: T009-T013 all parallel, T014-T015 parallel

**Maximum parallelization**: 3 concurrent tasks (during Phase 3 validation)
